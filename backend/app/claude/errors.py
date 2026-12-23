"""Failures, in words we can show to the user."""

import anthropic


class ClaudeError(Exception):
    """A failure we can explain to the user."""


def explain(error: anthropic.APIError) -> str:
    if isinstance(error, anthropic.AuthenticationError | anthropic.PermissionDeniedError):
        return "The Claude API key was rejected. Check the key in .env."
    if isinstance(error, anthropic.RateLimitError):
        return "Claude is busy right now. Please try again in a minute."
    if isinstance(error, anthropic.APITimeoutError):
        return "Claude took too long to reply. Please try again."
    if isinstance(error, anthropic.APIConnectionError):
        return "Could not reach Claude. Check the connection and try again."
    return "Claude could not complete this step. Please try again."
