"""Shared test helpers: a temporary database, a fake Claude and a fake trials service."""

import asyncio
from collections.abc import AsyncIterator, Callable, Sequence
from uuid import uuid4

import httpx
import pytest
from pymongo import AsyncMongoClient

from app import search
from app.config import Settings
from app.db import Database, Store
from app.models import Article, Citation, Segment, Trial, Turn, Understanding
from app.trials import TrialsClient

ARTICLE_DEFAULTS = {
    "topic": "glioblastoma",
    "journal": "Test Journal",
    "year": 2005,
    "pub_types": "Journal Article",
    "mesh_terms": "",
    "nct_ids": "",
    "doi": "",
    "authors": "Stupp R|Mason WP",
    "collective_name": "",
    "comments_corrections": "",
}


def article(pmid: str, title: str, abstract: str | None = None, **fields: object) -> dict[str, object]:
    return {
        **ARTICLE_DEFAULTS,
        "pmid": pmid,
        "title": title,
        "abstract": abstract or f"Abstract {pmid}.",
        **fields,
    }


def trial(nct_id: str, status: str = "RECRUITING") -> dict[str, object]:
    return {
        "nct_id": nct_id,
        "title": f"Trial {nct_id}",
        "status": status,
        "url": f"https://example.org/{nct_id}",
    }


@pytest.fixture
async def db() -> AsyncIterator[Database]:
    """An empty database that is dropped after the test. The real one is never touched."""
    client: AsyncMongoClient = AsyncMongoClient(
        Settings().mongo_uri, tz_aware=True, serverSelectionTimeoutMS=2000
    )
    name = f"medint_test_{uuid4().hex[:12]}"
    try:
        await Store(client[name]).create_indexes()
        await search.create_indexes(client[name])
        yield client[name]
    finally:
        while _open_clients:
            trials = _open_clients.pop()
            # Let requests finish: MongoDB still carries out a write that we cancel halfway
            await asyncio.gather(*(f.task for f in trials._fetches.values()), return_exceptions=True)
            await trials.close()
        await client.drop_database(name)
        await client.close()


@pytest.fixture
def store(db: Database) -> Store:
    return Store(db)


class FakeClaude:
    """Gives fixed answers. Set `fail` to the name of a step to make it raise."""

    def __init__(self) -> None:
        self.fail: dict[str, Exception] = {}
        self.calls: list[str] = []
        self.understanding = Understanding(
            conditions=["glioblastoma"],
            standalone_question="Does it help?",
            queries=["temozolomide radiotherapy"],
        )
        self.picks: list[str] = ["1", "2"]
        self.matches: list[tuple[str, str]] = [("NCT1", "Same treatment.")]
        self.cite = True
        self.seen_previous: list[Turn] = []
        self.write_gate: asyncio.Event | None = None

    def _step(self, name: str) -> None:
        self.calls.append(name)
        if name in self.fail:
            raise self.fail[name]

    async def understand(self, question: str, previous: Sequence[Turn], on_usage: object) -> Understanding:
        self._step("understand")
        self.seen_previous = list(previous)
        return self.understanding

    async def pick(self, question: str, candidates: Sequence[Article], on_usage: object) -> list[str]:
        self._step("pick")
        return self.picks

    async def rank_trials(
        self, question: str, trials: Sequence[Trial], on_usage: object
    ) -> list[tuple[str, str]]:
        self._step("rank_trials")
        return self.matches

    async def write(
        self, question: str, articles: Sequence[Article], on_usage: object
    ) -> AsyncIterator[list[Segment]]:
        yield [Segment(text="Yes")]
        if self.write_gate:
            await self.write_gate.wait()
        self._step("write")
        # Cites the last paper first, so the tests can see that numbering follows the text
        citations = [Citation(pmid=articles[-1].pmid, number=1, quote="It helped.")] if self.cite else []
        yield [Segment(text="Yes, "), Segment(text="it helps.", citations=citations)]


@pytest.fixture
def claude() -> FakeClaude:
    return FakeClaude()


Handler = Callable[[httpx.Request], object]


# Closed before the database is dropped. A request still running would otherwise recreate it.
_open_clients: list[TrialsClient] = []


def make_trials(db: Database, handler: Handler, **overrides: object) -> TrialsClient:
    settings = Settings(
        **{"trials_backoff_seconds": 0, "trials_timeout_seconds": 0.2, "trials_max_attempts": 4, **overrides}
    )
    http = httpx.AsyncClient(transport=httpx.MockTransport(handler), base_url="http://trials.test")  # type: ignore[arg-type]
    client = TrialsClient(db, settings, http)
    _open_clients.append(client)
    return client


def trials_ok(_: httpx.Request) -> httpx.Response:
    return httpx.Response(200, json={"trials": [trial("NCT1"), trial("NCT2")]})


def trials_down(_: httpx.Request) -> httpx.Response:
    return httpx.Response(503, json={"error": "unavailable"})
