"""What the trials client returns and raises."""

from collections.abc import Awaitable, Callable
from datetime import datetime

from pydantic import BaseModel

from app.models import Trial

OnAttempt = Callable[[int], Awaitable[None]]


class TrialsUnavailable(Exception):
    pass


class TrialList(BaseModel):
    trials: list[Trial]
    fetched_at: datetime
    stale: bool = False
