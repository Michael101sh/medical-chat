"""The three blocks of an answer: bottom line, studies and trials."""

from datetime import datetime

from pydantic import BaseModel

from app.models.common import BlockStatus, Stage


class Citation(BaseModel):
    pmid: str
    number: int
    quote: str


class Segment(BaseModel):
    """A run of text and the passages that support it."""

    text: str
    citations: list[Citation] = []


class BottomLine(BaseModel):
    status: BlockStatus = "running"
    stage: Stage | None = "understanding"
    segments: list[Segment] = []
    supported: bool = False  # at least one citation
    message: str | None = None  # why it is empty or failed


class Study(BaseModel):
    pmid: str
    title: str
    authors: str
    journal: str
    year: int | None
    study_type: str
    doi: str | None = None
    concern: bool = False  # the journal published an expression of concern
    number: int | None = None  # citation number. None: read, but not cited


class Studies(BaseModel):
    status: BlockStatus = "running"
    items: list[Study] = []
    message: str | None = None


class Trial(BaseModel):
    nct_id: str
    title: str
    phases: list[str] = []
    interventions: list[str] = []
    countries: list[str] = []
    enrollment: int | None = None
    start_date: str | None = None
    summary: str = ""
    url: str
    reason: str | None = None  # why it may fit this question


class Trials(BaseModel):
    status: BlockStatus = "running"
    items: list[Trial] = []
    available: int = 0  # how many recruiting trials we chose from
    ranked: bool = False
    fetched_at: datetime | None = None
    stale: bool = False  # the service failed and this is an older list
    attempt: int = 0
    max_attempts: int = 0
    message: str | None = None
