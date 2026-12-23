"""Reading and writing chats and turns."""

from pymongo import ASCENDING, DESCENDING, ReturnDocument
from pymongo.errors import DuplicateKeyError

from app.db.errors import ChatBusy, IdConflict
from app.db.types import Database, Document
from app.models import Chat, ChatSummary, Turn, now

# There is no login yet. Every chat belongs to this user, so real users can be added later.
DEFAULT_USER = "default"
TITLE_LENGTH = 80


def _turn(doc: Document) -> Turn:
    return Turn.model_validate({**doc, "id": doc["_id"]})


class Store:
    def __init__(self, db: Database) -> None:
        self.chats = db["chats"]
        self.turns = db["turns"]

    async def create_indexes(self) -> None:
        await self.chats.create_index([("user_id", ASCENDING), ("updated_at", DESCENDING)])
        await self.turns.create_index([("chat_id", ASCENDING), ("created_at", ASCENDING)])
        # MongoDB itself guarantees one answer in progress per chat, even if two requests race
        await self.turns.create_index(
            "chat_id", unique=True, partialFilterExpression={"active": True}, name="one_active_turn_per_chat"
        )

    async def add_turn(self, turn: Turn) -> tuple[Turn, bool]:
        """Save a question. Returns the saved turn, and False if this same request was already saved."""
        created = True
        try:
            await self.turns.insert_one({"_id": turn.id, **turn.model_dump(exclude={"id"})})
        except DuplicateKeyError:
            existing = await self.get_turn(turn.id)
            if existing is None:
                raise ChatBusy from None
            if (existing.chat_id, existing.question) != (turn.chat_id, turn.question):
                raise IdConflict from None
            turn, created = existing, False
        title = (
            turn.question if len(turn.question) <= TITLE_LENGTH else turn.question[: TITLE_LENGTH - 1] + "…"
        )
        await self.chats.update_one(
            {"_id": turn.chat_id},
            {
                "$setOnInsert": {"user_id": DEFAULT_USER, "title": title, "created_at": turn.created_at},
                "$max": {"updated_at": turn.created_at},
            },
            upsert=True,
        )
        return turn, created

    async def get_turn(self, turn_id: str) -> Turn | None:
        doc = await self.turns.find_one({"_id": turn_id})
        return _turn(doc) if doc else None

    async def update_turn(self, turn_id: str, fields: Document) -> None:
        """Set only the given fields, so the answer and the trials can be saved at the same time."""
        await self.turns.update_one({"_id": turn_id}, {"$set": fields})

    async def add_usage(self, turn_id: str, usage: Document) -> None:
        await self.turns.update_one({"_id": turn_id}, {"$push": {"usage": usage}})

    async def activate(self, turn_id: str, fields: Document) -> Turn | None:
        """Start work again on a finished turn. None if it is missing or already being worked on."""
        try:
            doc = await self.turns.find_one_and_update(
                {"_id": turn_id, "active": False},
                {"$set": {**fields, "active": True, "runs": 1}},
                return_document=ReturnDocument.AFTER,
            )
        except DuplicateKeyError:
            raise ChatBusy from None
        return _turn(doc) if doc else None

    async def finish(self, turn_id: str) -> None:
        doc = await self.turns.find_one_and_update({"_id": turn_id}, {"$set": {"active": False}})
        if doc:
            await self.chats.update_one({"_id": doc["chat_id"]}, {"$set": {"updated_at": now()}})

    async def interrupted_turns(self) -> list[Turn]:
        return [_turn(doc) async for doc in self.turns.find({"active": True})]

    async def previous_turns(self, turn: Turn, limit: int = 3) -> list[Turn]:
        cursor = (
            self.turns.find({"chat_id": turn.chat_id, "created_at": {"$lt": turn.created_at}})
            .sort("created_at", DESCENDING)
            .limit(limit)
        )
        return [_turn(doc) async for doc in cursor][::-1]

    async def list_chats(self, limit: int = 100) -> list[ChatSummary]:
        active = set(await self.turns.distinct("chat_id", {"active": True}))
        cursor = self.chats.find({"user_id": DEFAULT_USER}).sort("updated_at", DESCENDING).limit(limit)
        return [
            ChatSummary.model_validate({**doc, "id": doc["_id"], "active": doc["_id"] in active})
            async for doc in cursor
        ]

    async def get_chat(self, chat_id: str) -> Chat | None:
        doc = await self.chats.find_one({"_id": chat_id, "user_id": DEFAULT_USER})
        if doc is None:
            return None
        turns = [_turn(t) async for t in self.turns.find({"chat_id": chat_id}).sort("created_at", ASCENDING)]
        return Chat(id=chat_id, title=doc["title"], turns=turns)
