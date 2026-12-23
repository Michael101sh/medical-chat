"""Request bodies. Responses use the models in app.models."""

from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, StringConstraints

from app.models import RetryTarget


class AskRequest(BaseModel):
    id: UUID  # made by the browser, so sending the same question twice is harmless
    question: Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=2000)]


class RetryRequest(BaseModel):
    target: RetryTarget
