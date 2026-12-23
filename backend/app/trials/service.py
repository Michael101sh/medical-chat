"""One request to the trials service."""

import asyncio
from typing import Any

import httpx

from app.models import Condition, Trial


async def request_trials(http: httpx.AsyncClient, condition: Condition, seconds: float) -> list[Trial]:
    async with asyncio.timeout(seconds):
        response = await http.get("/trials", params={"condition": condition})
    response.raise_for_status()
    body: Any = response.json()
    if not isinstance(body, dict) or not isinstance(body.get("trials"), list):
        raise ValueError("unexpected reply from the trials service")
    # The page promises trials that are recruiting now, so do not rely on the service for that
    return [Trial.model_validate(t) for t in body["trials"] if t.get("status") == "RECRUITING"]
