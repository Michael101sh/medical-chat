"""Background jobs. They belong to the server, so an answer is finished even if the page is closed.

Jobs run inside this process, so run a single backend process per database.
"""

import asyncio
import logging

from app.db import Store
from app.models import BottomLine, RetryTarget, Studies, Trials, Turn
from app.pipeline import Pipeline

log = logging.getLogger(__name__)

MAX_RUNS = 2
INTERRUPTED = "This was interrupted. Please try again."


class Jobs:
    def __init__(self, store: Store, pipeline: Pipeline) -> None:
        self.store = store
        self.pipeline = pipeline
        self._tasks: set[asyncio.Task[None]] = set()

    def start(self, turn: Turn, *, refresh_trials: bool = False) -> None:
        # asyncio keeps only weak references to tasks, so we hold them until they finish
        task = asyncio.create_task(self._run(turn, refresh_trials))
        self._tasks.add(task)
        task.add_done_callback(self._tasks.discard)

    async def _run(self, turn: Turn, refresh_trials: bool) -> None:
        # On shutdown the task is cancelled and the turn stays active, so resume() picks it up
        try:
            await self.pipeline.run(turn, refresh_trials=refresh_trials)
        except Exception:
            log.exception("turn %s failed", turn.id)
            try:
                await self._fail_unfinished(turn.id)
            except Exception:
                # The chat must still be released, or it refuses every new question
                log.exception("could not mark turn %s as failed", turn.id)
        await self.store.finish(turn.id)

    async def retry(self, turn_id: str, target: RetryTarget) -> Turn | None:
        if target == "answer":
            fields = {"bottom_line": BottomLine().model_dump(), "studies": Studies().model_dump()}
            turn = await self.store.activate(turn_id, fields)
        else:
            # Keep the old trials on screen while the new list loads
            turn = await self.store.activate(turn_id, {"trials.status": "running", "trials.message": None})
        if turn:
            self.start(turn, refresh_trials=target == "trials")
        return turn

    async def resume(self) -> None:
        """Continue answers that a restart cut off. Give up after one more try."""
        for turn in await self.store.interrupted_turns():
            if turn.runs >= MAX_RUNS:
                await self._fail_unfinished(turn.id)
                await self.store.finish(turn.id)
                continue
            log.info("resuming turn %s", turn.id)
            turn.runs += 1
            await self.store.update_turn(turn.id, {"runs": turn.runs})
            self.start(turn)

    async def _fail_unfinished(self, turn_id: str) -> None:
        turn = await self.store.get_turn(turn_id)
        if turn is None:
            return
        blocks: dict[str, BottomLine | Studies | Trials] = {
            "bottom_line": turn.bottom_line,
            "studies": turn.studies,
            "trials": turn.trials,
        }
        fields = {
            f"{name}.{key}": value
            for name, block in blocks.items()
            if block.status == "running"
            for key, value in (("status", "failed"), ("message", INTERRUPTED))
        }
        if fields:
            await self.store.update_turn(turn_id, fields)

    async def close(self) -> None:
        tasks = list(self._tasks)
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
