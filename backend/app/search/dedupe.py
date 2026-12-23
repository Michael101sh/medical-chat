"""Merging papers that were published more than once."""

import re
from collections.abc import Sequence

from app.models import Article

MIN_TITLE_WORDS = 5  # shorter titles, such as "Heart failure.", are shared by unrelated papers


def _normalize(text: str) -> str:
    return re.sub(r"\W+", " ", text).strip().lower()


def merge_duplicates(articles: Sequence[Article]) -> list[Article]:
    """Some guidelines and reviews are published several times. Keep the newest, at the best position."""
    kept: list[Article] = []
    position: dict[str, int] = {}
    for article in articles:
        title, abstract = _normalize(article.title), _normalize(article.abstract)
        keys = [abstract] if abstract else []
        if len(title.split()) >= MIN_TITLE_WORDS:
            keys.append(title)
        found = next((position[key] for key in keys if key in position), None)
        if found is None:
            found = len(kept)
            kept.append(article)
        elif (article.year or 0) > (kept[found].year or 0):
            kept[found] = article
        for key in keys:
            position.setdefault(key, found)
    return kept
