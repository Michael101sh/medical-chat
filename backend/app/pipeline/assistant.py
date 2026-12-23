"""What the pipeline needs from Claude. Tests use a fake one."""

from collections.abc import AsyncIterator, Sequence
from typing import Protocol

from app.claude import UsageSink
from app.models import Article, Segment, Trial, Turn, Understanding


class Assistant(Protocol):
    async def understand(
        self, question: str, previous: Sequence[Turn], on_usage: UsageSink
    ) -> Understanding: ...
    async def pick(self, question: str, candidates: Sequence[Article], on_usage: UsageSink) -> list[str]: ...
    async def rank_trials(
        self, question: str, trials: Sequence[Trial], on_usage: UsageSink
    ) -> list[tuple[str, str]]: ...
    def write(
        self, question: str, articles: Sequence[Article], on_usage: UsageSink
    ) -> AsyncIterator[list[Segment]]: ...
