"""The trials path: fetch the recruiting trials and rank them for the question."""

import asyncio
from collections.abc import Sequence

from app.claude import ClaudeError
from app.db import Store
from app.models import Trial, Trials, Turn, Understanding
from app.pipeline.assistant import Assistant
from app.pipeline.messages import error_message
from app.pipeline.usage import usage_sink
from app.trials import TrialList, TrialsClient, TrialsUnavailable

UNRANKED_TRIALS = 5


class TrialsStep:
    def __init__(self, store: Store, claude: Assistant, trials: TrialsClient) -> None:
        self.store = store
        self.claude = claude
        self.trials = trials

    async def build(self, turn: Turn, understanding: Understanding, refresh: bool) -> None:
        async def on_attempt(attempt: int) -> None:
            await self.store.update_turn(
                turn.id, {"trials.attempt": attempt, "trials.max_attempts": self.trials.max_attempts}
            )

        try:
            lists: list[TrialList] = await asyncio.gather(
                *(self.trials.get(c, on_attempt, refresh=refresh) for c in understanding.conditions)
            )
            # A trial can be listed under two conditions
            trials = list({trial.nct_id: trial for found in lists for trial in found.trials}.values())
            items, ranked = await self._rank(turn, understanding.standalone_question, trials)
            block = Trials(
                status="done" if items else "empty",
                items=items,
                available=len(trials),
                ranked=ranked,
                fetched_at=min(found.fetched_at for found in lists),
                stale=any(found.stale for found in lists),
            )
            await self.store.update_turn(turn.id, {"trials": block.model_dump()})
        except TrialsUnavailable:
            await self.store.update_turn(
                turn.id,
                {"trials.status": "failed", "trials.message": "The trials registry is not responding."},
            )
        except Exception as error:
            await self.store.update_turn(
                turn.id, {"trials.status": "failed", "trials.message": error_message(error)}
            )

    async def _rank(self, turn: Turn, question: str, trials: Sequence[Trial]) -> tuple[list[Trial], bool]:
        if not trials:
            return [], True
        try:
            matches = await self.claude.rank_trials(question, trials, usage_sink(self.store, turn))
        except ClaudeError:
            return list(trials[:UNRANKED_TRIALS]), False
        reasons = dict(matches)
        by_id = {trial.nct_id: trial for trial in trials}
        return [by_id[i].model_copy(update={"reason": r}) for i, r in reasons.items() if i in by_id], True
