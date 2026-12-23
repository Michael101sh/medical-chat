"""What each call cost, so it can be saved with the answer."""

from collections.abc import Awaitable, Callable
from typing import Any

# US dollars per million tokens: input, output. Only used to log what an answer cost.
PRICES = {"claude-haiku-5-5": (0.10, 0.50), "claude-opus-5-6": (4.0, 20.0)}

UsageSink = Callable[[dict[str, Any]], Awaitable[None]]


def usage_record(step: str, model: str, usage: Any) -> dict[str, Any]:
    input_price, output_price = PRICES.get(model, (0.0, 0.0))
    cost = (usage.input_tokens * input_price + usage.output_tokens * output_price) / 1_000_000
    return {
        "step": step,
        "model": model,
        "input_tokens": usage.input_tokens,
        "output_tokens": usage.output_tokens,
        "cost_usd": round(cost, 6),
    }
