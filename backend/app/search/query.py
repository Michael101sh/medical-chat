"""Run each query in MongoDB and merge the results by rank."""

import asyncio
import re
from collections import defaultdict
from collections.abc import Sequence

from app.db import Database
from app.models import Article, Condition
from app.search.dedupe import merge_duplicates
from app.search.study_types import evidence_weight

PER_QUERY = 150
CANDIDATES = 60
RANK_SMOOTHING = 20  # how much being first in one query counts against being good in several

FIELDS = {name: 1 for name in Article.model_fields} | {"_id": 0}
SCORE = {"$meta": "textScore"}


def clean_query(query: str) -> str:
    """MongoDB reads "-word" as "exclude" and quotes as "must contain", so keep plain words only."""
    words = re.sub(r"[^\w]+", " ", query).split()
    return " ".join(word for word in words if word not in {"AND", "OR", "NOT"})


async def _run_query(db: Database, conditions: Sequence[Condition], query: str) -> list[Article]:
    cursor = (
        db["articles"]
        .find(
            {
                "$text": {"$search": query},
                "topic": {"$in": list(conditions)},
                "pub_types": {"$not": re.compile("Retracted Publication")},
                "comments_corrections": {"$not": re.compile("RetractionIn")},
            },
            {**FIELDS, "score": SCORE},
        )
        .sort([("score", SCORE)])
        .limit(PER_QUERY)
    )
    scored = [(doc["score"], Article.model_validate(doc)) async for doc in cursor]
    scored.sort(key=lambda pair: pair[0] * evidence_weight(pair[1].pub_types), reverse=True)
    return [article for _, article in scored]


async def search(db: Database, conditions: Sequence[Condition], queries: Sequence[str]) -> list[Article]:
    """Papers that rank well across the queries, best first. Retracted papers are left out."""
    cleaned = list(dict.fromkeys(q for q in map(clean_query, queries) if q))
    results = await asyncio.gather(*(_run_query(db, conditions, query) for query in cleaned))
    scores: dict[str, float] = defaultdict(float)
    by_pmid: dict[str, Article] = {}
    for articles in results:
        for rank, article in enumerate(articles):
            scores[article.pmid] += 1 / (RANK_SMOOTHING + rank)
            by_pmid[article.pmid] = article
    ordered = sorted(by_pmid.values(), key=lambda a: scores[a.pmid], reverse=True)
    return merge_duplicates(ordered)[:CANDIDATES]
