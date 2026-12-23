"""The papers path: search, pick the papers, write the bottom line."""

import time
from collections.abc import Sequence

from app.claude import ClaudeError
from app.db import Database, Store
from app.models import Article, BottomLine, Segment, Studies, Turn, Understanding
from app.pipeline.assistant import Assistant
from app.pipeline.messages import NO_PAPERS, error_message
from app.pipeline.usage import usage_sink
from app.search import search, to_study

SAVE_EVERY_SECONDS = 0.4
MAX_PICKS = 10


class AnswerStep:
    def __init__(self, db: Database, store: Store, claude: Assistant) -> None:
        self.db = db
        self.store = store
        self.claude = claude

    async def save(self, turn: Turn, bottom_line: BottomLine, studies: Studies) -> None:
        await self.store.update_turn(
            turn.id, {"bottom_line": bottom_line.model_dump(), "studies": studies.model_dump()}
        )

    async def build(self, turn: Turn, understanding: Understanding) -> None:
        studies = Studies()
        try:
            await self.store.update_turn(turn.id, {"bottom_line.stage": "searching"})
            candidates = await search(self.db, understanding.conditions, understanding.queries)
            articles = await self._pick(turn, understanding, candidates) if candidates else []
            if not articles:
                await self.save(
                    turn,
                    BottomLine(status="empty", stage=None, message=NO_PAPERS),
                    Studies(status="empty"),
                )
                return

            # Show the papers while the bottom line is still being written
            studies = Studies(items=[to_study(article) for article in articles])
            await self.store.update_turn(
                turn.id, {"studies": studies.model_dump(), "bottom_line.stage": "reading"}
            )
            segments = await self._write(turn, understanding, articles)

            numbers = {c.pmid: c.number for segment in segments for c in segment.citations}
            for study in studies.items:
                study.number = numbers.get(study.pmid)
            studies.items.sort(key=lambda study: study.number or len(articles) + 1)
            studies.status = "done"
            await self.save(
                turn,
                BottomLine(status="done", stage=None, segments=segments, supported=bool(numbers)),
                studies,
            )
        except Exception as error:
            message = error_message(error)
            # Papers we already chose are still useful, so keep them
            studies.status = "done" if studies.items else "failed"
            studies.message = None if studies.items else message
            await self.save(turn, BottomLine(status="failed", stage=None, message=message), studies)

    async def _pick(
        self, turn: Turn, understanding: Understanding, candidates: Sequence[Article]
    ) -> list[Article]:
        question = understanding.standalone_question
        by_pmid = {article.pmid: article for article in candidates}
        try:
            pmids = await self.claude.pick(question, candidates, usage_sink(self.store, turn))
        except ClaudeError:
            # Our own ranking is good enough to continue without this step
            pmids = list(by_pmid)
        # Claude may only choose from the list we gave it
        return [by_pmid[pmid] for pmid in dict.fromkeys(pmids) if pmid in by_pmid][:MAX_PICKS]

    async def _write(
        self, turn: Turn, understanding: Understanding, articles: Sequence[Article]
    ) -> list[Segment]:
        segments: list[Segment] = []
        saved_at = 0.0
        async for segments in self.claude.write(
            understanding.standalone_question, articles, usage_sink(self.store, turn)
        ):
            if time.monotonic() - saved_at >= SAVE_EVERY_SECONDS:
                await self.store.update_turn(
                    turn.id,
                    {
                        "bottom_line.stage": "writing",
                        "bottom_line.segments": [segment.model_dump() for segment in segments],
                    },
                )
                saved_at = time.monotonic()
        if not segments:
            raise ClaudeError("Claude returned an empty answer. Please try again.")
        return segments
