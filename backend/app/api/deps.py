"""What the route handlers need, taken from the running app."""

from typing import Annotated

from fastapi import Depends, Request

from app.db import Store
from app.jobs import Jobs


def get_store(request: Request) -> Store:
    store: Store = request.app.state.store
    return store


def get_jobs(request: Request) -> Jobs:
    jobs: Jobs = request.app.state.jobs
    return jobs


StoreDep = Annotated[Store, Depends(get_store)]
JobsDep = Annotated[Jobs, Depends(get_jobs)]
