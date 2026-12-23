"""The REST API. The page asks with POST, then polls GET until the answer is complete."""

from fastapi import APIRouter

from app.api import chats, health, turns

router = APIRouter(prefix="/api")
for module in (chats, turns, health):
    router.include_router(module.router)

__all__ = ["router"]
