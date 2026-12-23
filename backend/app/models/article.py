"""A paper from the articles collection."""

from pydantic import BaseModel


class Article(BaseModel):
    """The fields of a paper that we use."""

    pmid: str
    title: str
    abstract: str = ""
    journal: str = ""
    year: int | None = None
    pub_types: str = ""
    authors: str = ""
    collective_name: str = ""
    doi: str = ""
    comments_corrections: str = ""
