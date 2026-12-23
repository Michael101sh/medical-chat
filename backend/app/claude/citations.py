"""Claude's text and citations, in our own shape."""

from collections.abc import Sequence

from anthropic.types.beta import BetaMessage

from app.models import Article, Citation, Segment


def to_segments(message: BetaMessage, articles: Sequence[Article]) -> list[Segment]:
    """Turn Claude's text and citations into our own shape. Papers are numbered in order of first use."""
    numbers: dict[str, int] = {}
    segments: list[Segment] = []
    for block in message.content:
        if block.type != "text" or not block.text:
            continue
        citations: list[Citation] = []
        for source in block.citations or []:
            if source.type != "char_location":
                continue
            pmid = articles[source.document_index].pmid
            number = numbers.setdefault(pmid, len(numbers) + 1)
            citations.append(Citation(pmid=pmid, number=number, quote=source.cited_text.strip()))
        segments.append(Segment(text=block.text, citations=citations))
    return segments
