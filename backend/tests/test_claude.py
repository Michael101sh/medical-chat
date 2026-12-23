from anthropic.types.beta import BetaMessage

from app.claude import to_segments
from app.models import Article


def location(index: int, quote: str) -> dict[str, object]:
    return {
        "type": "char_location",
        "document_index": index,
        "document_title": None,
        "file_id": None,
        "start_char_index": 0,
        "end_char_index": 5,
        "cited_text": quote,
    }


def test_papers_are_numbered_in_order_of_first_use() -> None:
    message = BetaMessage.model_validate(
        {
            "id": "m",
            "type": "message",
            "role": "assistant",
            "model": "claude-opus-5-6",
            "stop_reason": "end_turn",
            "usage": {"input_tokens": 1, "output_tokens": 1},
            "content": [
                {"type": "thinking", "thinking": "", "signature": "s"},
                {"type": "text", "text": "A ", "citations": [location(2, " third ")]},
                {
                    "type": "text",
                    "text": "B ",
                    "citations": [location(0, "first"), location(2, "third again")],
                },
                {"type": "text", "text": ".", "citations": None},
            ],
        }
    )
    articles = [Article(pmid=p, title=p) for p in ("p0", "p1", "p2")]
    segments = to_segments(message, articles)
    assert [s.text for s in segments] == ["A ", "B ", "."]
    assert [(c.pmid, c.number, c.quote) for s in segments for c in s.citations] == [
        ("p2", 1, "third"),
        ("p0", 2, "first"),
        ("p2", 1, "third again"),
    ]
