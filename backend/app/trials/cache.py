"""The last good list for each condition, kept in MongoDB."""

from app.db import Database
from app.models import Condition
from app.trials.types import TrialList


class TrialCache:
    def __init__(self, db: Database) -> None:
        self.collection = db["trials_cache"]

    async def get(self, condition: Condition) -> TrialList | None:
        doc = await self.collection.find_one({"_id": condition})
        return TrialList.model_validate(doc) if doc else None

    async def save(self, condition: Condition, found: TrialList) -> None:
        await self.collection.replace_one(
            {"_id": condition}, found.model_dump(exclude={"stale"}), upsert=True
        )
