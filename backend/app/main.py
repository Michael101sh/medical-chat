import asyncio
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from pymongo import AsyncMongoClient

from app import search
from app.api import router
from app.claude import Claude
from app.config import get_settings
from app.db import MongoClient, Store
from app.jobs import Jobs
from app.pipeline import Pipeline
from app.trials import TrialsClient

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    client: MongoClient = AsyncMongoClient(settings.mongo_uri, tz_aware=True)
    db = client[settings.mongo_db]
    store = Store(db)
    claude = Claude(settings)
    trials = TrialsClient(db, settings)
    jobs = Jobs(store, Pipeline(db, store, claude, trials))
    app.state.db, app.state.store, app.state.jobs = db, store, jobs

    # Created on every start, because `docker compose down -v` removes them. Does nothing if they exist.
    await asyncio.gather(store.create_indexes(), search.create_indexes(db))
    await jobs.resume()
    prewarm = asyncio.create_task(trials.prewarm()) if settings.trials_prewarm else None
    yield
    await jobs.close()
    if prewarm:
        prewarm.cancel()
    await trials.close()
    await claude.close()
    await client.close()


app = FastAPI(title="Medint clinical answers", lifespan=lifespan)
app.include_router(router)
