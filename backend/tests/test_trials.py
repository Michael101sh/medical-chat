import asyncio
from datetime import timedelta

import httpx
import pytest

from app.db import Database
from app.models import now
from app.trials import TrialsUnavailable
from tests.conftest import make_trials, trial, trials_down, trials_ok


class Attempts(list[int]):
    async def record(self, attempt: int) -> None:
        self.append(attempt)


async def test_retries_after_an_error_and_reports_each_attempt(db: Database) -> None:
    replies = iter([503, 503, 200])

    def handler(request: httpx.Request) -> httpx.Response:
        return trials_ok(request) if next(replies) == 200 else trials_down(request)

    attempts = Attempts()
    result = await make_trials(db, handler).get("sepsis", attempts.record)
    assert [t.nct_id for t in result.trials] == ["NCT1", "NCT2"]
    assert attempts == [1, 2, 3]


async def test_gives_up_on_a_hanging_service(db: Database) -> None:
    calls = 0

    async def hang(_: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        await asyncio.sleep(60)
        raise AssertionError

    client = make_trials(db, hang, trials_timeout_seconds=0.02, trials_max_attempts=3)
    async with asyncio.timeout(3):
        with pytest.raises(TrialsUnavailable):
            await client.get("sepsis", Attempts().record)
    assert calls == 3


async def test_second_request_uses_the_cache(db: Database) -> None:
    await make_trials(db, trials_ok).get("sepsis", Attempts().record)
    # A new client with a broken service still answers, so the list came from MongoDB
    result = await make_trials(db, trials_down).get("sepsis", Attempts().record)
    assert len(result.trials) == 2
    assert not result.stale


async def test_old_list_is_returned_as_stale_when_the_service_is_down(db: Database) -> None:
    await make_trials(db, trials_ok).get("sepsis", Attempts().record)
    await db["trials_cache"].update_one(
        {"_id": "sepsis"}, {"$set": {"fetched_at": now() - timedelta(days=3)}}
    )
    result = await make_trials(db, trials_down).get("sepsis", Attempts().record)
    assert result.stale
    assert len(result.trials) == 2


async def test_requests_at_the_same_time_share_one_call(db: Database) -> None:
    calls = 0

    async def slow(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        await asyncio.sleep(0.05)
        return trials_ok(request)

    client = make_trials(db, slow)
    await asyncio.gather(*(client.get("sepsis", Attempts().record) for _ in range(5)))
    assert calls == 1


async def test_only_recruiting_trials_are_kept(db: Database) -> None:
    def handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"trials": [trial("NCT1"), trial("NCT2", status="COMPLETED")]})

    result = await make_trials(db, handler).get("sepsis", Attempts().record)
    assert [t.nct_id for t in result.trials] == ["NCT1"]


async def test_malformed_reply_counts_as_a_failure(db: Database) -> None:
    client = make_trials(db, lambda _: httpx.Response(200, text="<html>oops</html>"))
    with pytest.raises(TrialsUnavailable):
        await client.get("sepsis", Attempts().record)
