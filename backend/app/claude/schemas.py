"""The shapes we ask Claude to reply in."""

from pydantic import BaseModel

from app.models import Condition


class Picks(BaseModel):
    pmids: list[str]


class TrialMatch(BaseModel):
    nct_id: str
    reason: str


class TrialMatches(BaseModel):
    trials: list[TrialMatch]


class Plan(BaseModel):
    conditions: list[Condition]
    standalone_question: str
    queries: list[str]
