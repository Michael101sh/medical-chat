from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from pymongo import AsyncMongoClient

from app.config import get_settings


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    client: AsyncMongoClient = AsyncMongoClient(settings.mongo_uri)
    app.state.db = client[settings.mongo_db]
    yield
    await client.close()


app = FastAPI(title="Medint FS assessment", lifespan=lifespan)


@app.get("/api/health")
async def health(request: Request) -> dict[str, int | str | bool]:
    articles = await request.app.state.db["articles"].estimated_document_count()
    return {
        "status": "ok",
        "articles": articles,
        "claude_key_set": bool(get_settings().anthropic_api_key),
    }
