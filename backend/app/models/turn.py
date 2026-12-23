"""A question with its answer, and the chat that holds it."""

from datetime import datetime

from pydantic import BaseModel, Field

from app.models.blocks import BottomLine, Studies, Trials
from app.models.common import Condition, now


class Understanding(BaseModel):
    conditions: list[Condition]
    standalone_question: str
    queries: list[str]


class Turn(BaseModel):
    """One question and its whole answer, in one document."""

    id: str
    chat_id: str
    question: str
    created_at: datetime = Field(default_factory=now)
    active: bool = True  # a job is working on it
    runs: int = 1  # how many times a job was started, to stop endless resuming
    understanding: Understanding | None = None
    bottom_line: BottomLine = Field(default_factory=BottomLine)
    studies: Studies = Field(default_factory=Studies)
    trials: Trials = Field(default_factory=Trials)

    @property
    def answer_text(self) -> str:
        return "".join(segment.text for segment in self.bottom_line.segments)


class ChatSummary(BaseModel):
    id: str
    title: str
    created_at: datetime
    updated_at: datetime
    active: bool = False


class Chat(BaseModel):
    id: str
    title: str
    turns: list[Turn]
