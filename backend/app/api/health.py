"""Is the backend up, and is it set up?"""

from fastapi import APIRouter, Request

from app.config import get_settings

router = APIRouter()


@router.get("/health")
async def health(request: Request) -> dict[str, int | str | bool]:
    articles = await request.app.state.db["articles"].estimated_document_count()
    return {
        "status": "ok",
        "articles": articles,
        "claude_key_set": bool(get_settings().anthropic_api_key),
    }
