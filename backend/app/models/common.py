"""Small types used by several models."""

from datetime import UTC, datetime
from typing import Literal

Condition = Literal["glioblastoma", "type 2 diabetes", "heart failure", "sepsis"]
CONDITIONS: tuple[Condition, ...] = ("glioblastoma", "type 2 diabetes", "heart failure", "sepsis")

# running: being built. done: has content. empty: finished, and there is honestly nothing to show.
BlockStatus = Literal["running", "done", "empty", "failed"]
Stage = Literal["understanding", "searching", "reading", "writing"]
RetryTarget = Literal["answer", "trials"]


def now() -> datetime:
    return datetime.now(UTC)
