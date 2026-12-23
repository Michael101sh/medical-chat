"""Asking a question, and building a part of an answer again."""

from uuid import UUID

from fastapi import APIRouter, HTTPException, Response

from app.api.deps import JobsDep, StoreDep
from app.api.schemas import AskRequest, RetryRequest
from app.db import ChatBusy, IdConflict
from app.models import Turn

router = APIRouter()


@router.post("/chats/{chat_id}/turns", status_code=202)
async def ask(chat_id: UUID, body: AskRequest, store: StoreDep, jobs: JobsDep, response: Response) -> Turn:
    """Save the question and start building the answer. Returns before the answer exists."""
    try:
        turn, created = await store.add_turn(
            Turn(id=str(body.id), chat_id=str(chat_id), question=body.question)
        )
    except ChatBusy:
        raise HTTPException(409, "This chat is still working on the previous question") from None
    except IdConflict:
        raise HTTPException(409, "This ID was already used for another question") from None
    if created:
        jobs.start(turn)
    else:
        response.status_code = 200
    return turn


@router.post("/turns/{turn_id}/retry", status_code=202)
async def retry(turn_id: UUID, body: RetryRequest, store: StoreDep, jobs: JobsDep) -> Turn:
    """Build one part again: a failed answer, failed trials, or a fresh list of trials."""
    if await store.get_turn(str(turn_id)) is None:
        raise HTTPException(404, "Question not found")
    try:
        turn = await jobs.retry(str(turn_id), body.target)
    except ChatBusy:
        turn = None
    if turn is None:
        raise HTTPException(409, "This chat is still working on an answer")
    return turn
