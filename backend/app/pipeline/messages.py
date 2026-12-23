"""What the user reads when there is no answer."""

import logging

from app.claude import ClaudeError

log = logging.getLogger(__name__)

OUT_OF_SCOPE = (
    "This tool covers glioblastoma, type 2 diabetes, heart failure and sepsis. "
    "Please ask a treatment question about one of them."
)
NO_PAPERS = "None of the papers in our collection address this question."
UNEXPECTED = "Something went wrong. Please try again."


def error_message(error: Exception) -> str:
    if isinstance(error, ClaudeError):
        return str(error)
    log.error("unexpected error", exc_info=error)
    return UNEXPECTED
