"""Reading the chat history."""

from uuid import UUID

from fastapi import APIRouter, HTTPException

from app.api.deps import StoreDep
from app.models import Chat, ChatSummary

router = APIRouter()


@router.get("/chats")
async def list_chats(store: StoreDep) -> list[ChatSummary]:
    return await store.list_chats()


@router.get("/chats/{chat_id}")
async def get_chat(chat_id: UUID, store: StoreDep) -> Chat:
    chat = await store.get_chat(str(chat_id))
    if chat is None:
        raise HTTPException(404, "Chat not found")
    return chat
