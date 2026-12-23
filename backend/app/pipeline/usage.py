"""Saving what each Claude call cost with the question."""

from typing import Any

from app.claude import UsageSink
from app.db import Store
from app.models import Turn


def usage_sink(store: Store, turn: Turn) -> UsageSink:
    async def save(usage: dict[str, Any]) -> None:
        await store.add_usage(turn.id, usage)

    return save
