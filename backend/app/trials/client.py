"""Retries, caching and sharing one request between everyone who waits for it."""

import asyncio
import logging
import random
from datetime import timedelta

import httpx

from app.config import Settings
from app.db import Database
from app.models import CONDITIONS, Condition, now
from app.trials.cache import TrialCache
from app.trials.service import request_trials
from app.trials.types import OnAttempt, TrialList, TrialsUnavailable

log = logging.getLogger(__name__)


class _Fetch:
    """One request in progress. Everyone who needs the same condition waits for it together."""

    def __init__(self) -> None:
        self.attempt = 1
        self.listeners: list[OnAttempt] = []
        self.task: asyncio.Task[TrialList]


class TrialsClient:
    def __init__(self, db: Database, settings: Settings, http: httpx.AsyncClient | None = None) -> None:
        self.cache = TrialCache(db)
        self.max_attempts = settings.trials_max_attempts
        self.timeout = settings.trials_timeout_seconds
        self.backoff = settings.trials_backoff_seconds
        self.max_age = timedelta(hours=settings.trials_cache_hours)
        self.http = http or httpx.AsyncClient(base_url=settings.trials_url, timeout=None)
        self._fetches: dict[Condition, _Fetch] = {}

    async def get(self, condition: Condition, on_attempt: OnAttempt, *, refresh: bool = False) -> TrialList:
        """The recruiting trials for a condition. `refresh` skips a cached list that is still valid."""
        cached = await self.cache.get(condition)
        if cached and not refresh and now() - cached.fetched_at < self.max_age:
            return cached
        try:
            return await self._fetch_shared(condition, on_attempt)
        except TrialsUnavailable:
            if cached is None:
                raise
            return cached.model_copy(update={"stale": True})

    async def prewarm(self) -> None:
        """Fill the cache at startup, so the first question does not have to wait."""

        async def ignore(_: int) -> None: ...

        results = await asyncio.gather(*(self.get(c, ignore) for c in CONDITIONS), return_exceptions=True)
        for condition, result in zip(CONDITIONS, results, strict=True):
            if isinstance(result, BaseException):
                log.warning("could not preload trials for %s: %r", condition, result)

    async def close(self) -> None:
        tasks = [fetch.task for fetch in self._fetches.values()]
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        await self.http.aclose()

    async def _fetch_shared(self, condition: Condition, on_attempt: OnAttempt) -> TrialList:
        fetch = self._fetches.get(condition)
        if fetch is None:
            fetch = self._fetches[condition] = _Fetch()
            fetch.task = asyncio.create_task(self._fetch_with_retries(condition, fetch))
            fetch.task.add_done_callback(lambda _: self._fetches.pop(condition, None))
        fetch.listeners.append(on_attempt)
        await on_attempt(fetch.attempt)
        # shield: if one waiting job is cancelled, the others still get the result
        return await asyncio.shield(fetch.task)

    async def _fetch_with_retries(self, condition: Condition, fetch: _Fetch) -> TrialList:
        for attempt in range(1, self.max_attempts + 1):
            if attempt > 1:
                await asyncio.sleep(self.backoff * 2 ** (attempt - 2) * random.uniform(1, 1.5))
                fetch.attempt = attempt
                for listener in list(fetch.listeners):
                    await listener(attempt)
            try:
                trials = await request_trials(self.http, condition, self.timeout)
            except (httpx.HTTPError, TimeoutError, ValueError) as error:
                log.info("trials for %s, attempt %d: %r", condition, attempt, error)
                continue
            result = TrialList(trials=trials, fetched_at=now())
            await self.cache.save(condition, result)
            return result
        raise TrialsUnavailable(condition)
