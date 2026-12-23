"""The indexes on the articles collection."""

from pymongo import ASCENDING, TEXT

from app.db import Database


async def create_indexes(db: Database) -> None:
    articles = db["articles"]
    await articles.create_index([("pmid", ASCENDING)], unique=True)
    await articles.create_index(
        [("title", TEXT), ("mesh_terms", TEXT), ("abstract", TEXT)],
        weights={"title": 3, "mesh_terms": 2, "abstract": 1},
        name="article_text",
    )
