"""Understand the question once, then build the two paths side by side."""

import asyncio

from app.db import Database, Store
from app.models import BottomLine, Studies, Trials, Turn, Understanding
from app.pipeline.answer_step import AnswerStep
from app.pipeline.assistant import Assistant
from app.pipeline.messages import OUT_OF_SCOPE, error_message
from app.pipeline.trials_step import TrialsStep
from app.pipeline.usage import usage_sink
from app.trials import TrialsClient


class Pipeline:
    def __init__(self, db: Database, store: Store, claude: Assistant, trials: TrialsClient) -> None:
        self.store = store
        self.claude = claude
        self.answer = AnswerStep(db, store, claude)
        self.trials = TrialsStep(store, claude, trials)

    async def run(self, turn: Turn, *, refresh_trials: bool = False) -> None:
        """Build the parts that are not finished yet. Used for new, retried and resumed turns."""
        need_answer = "running" in (turn.bottom_line.status, turn.studies.status)
        need_trials = turn.trials.status == "running"

        try:
            understanding = turn.understanding or await self._understand(turn)
        except Exception as error:
            message = error_message(error)
            if need_answer:
                await self.answer.save(
                    turn,
                    BottomLine(status="failed", stage=None, message=message),
                    Studies(status="failed", message=message),
                )
            if need_trials:
                await self.store.update_turn(turn.id, {"trials.status": "failed", "trials.message": message})
            return

        if not understanding.conditions:
            if need_answer:
                await self.answer.save(
                    turn,
                    BottomLine(status="empty", stage=None, message=OUT_OF_SCOPE),
                    Studies(status="empty"),
                )
            if need_trials:
                await self.store.update_turn(turn.id, {"trials": Trials(status="empty").model_dump()})
            return

        async with asyncio.TaskGroup() as group:
            if need_answer:
                group.create_task(self.answer.build(turn, understanding))
            if need_trials:
                group.create_task(self.trials.build(turn, understanding, refresh_trials))

    async def _understand(self, turn: Turn) -> Understanding:
        previous = await self.store.previous_turns(turn)
        understanding = await self.claude.understand(turn.question, previous, usage_sink(self.store, turn))
        await self.store.update_turn(turn.id, {"understanding": understanding.model_dump()})
        return understanding
