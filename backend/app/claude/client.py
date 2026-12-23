"""The four things we ask Claude to do."""

import logging
from collections.abc import AsyncIterator, Sequence

import anthropic
from anthropic import AsyncAnthropic
from anthropic.types.beta import BetaContentBlockParam, BetaUserMessageParam
from pydantic import BaseModel, ValidationError

from app.claude import prompts
from app.claude.citations import to_segments
from app.claude.errors import ClaudeError, explain
from app.claude.schemas import Picks, Plan, TrialMatches
from app.claude.usage import UsageSink, usage_record
from app.config import Settings
from app.models import CONDITIONS, Article, Segment, Trial, Turn, Understanding
from app.search import study_type

log = logging.getLogger(__name__)

HELPER_TIMEOUT = 45.0
ANSWER_TIMEOUT = 90.0
FALLBACK_BETA = "server-side-fallback-2026-07-01"


class Claude:
    def __init__(self, settings: Settings) -> None:
        self.helper_model = settings.helper_model
        self.answer_model = settings.answer_model
        # An empty key would make the client raise at startup. Let the app start and explain it instead.
        self.client = AsyncAnthropic(api_key=settings.anthropic_api_key or "missing")

    async def close(self) -> None:
        await self.client.close()

    async def understand(self, question: str, previous: Sequence[Turn], on_usage: UsageSink) -> Understanding:
        history = "\n\n".join(f"Question: {t.question}\nAnswer: {t.answer_text}" for t in previous)
        content = f"<question>\n{question}\n</question>"
        if history:
            content = f"<earlier_conversation>\n{history}\n</earlier_conversation>\n\n{content}"
        plan = await self._structured("understand", prompts.UNDERSTAND, content, Plan, on_usage)
        return Understanding(
            conditions=[c for c in CONDITIONS if c in plan.conditions],
            standalone_question=plan.standalone_question.strip() or question,
            queries=plan.queries[:5],
        )

    async def pick(self, question: str, candidates: Sequence[Article], on_usage: UsageSink) -> list[str]:
        lines = "\n".join(f"{a.pmid} | {a.year} | {study_type(a.pub_types)} | {a.title}" for a in candidates)
        content = f"<papers>\n{lines}\n</papers>\n\n<question>\n{question}\n</question>"
        picks = await self._structured("pick", prompts.PICK, content, Picks, on_usage)
        return picks.pmids

    async def rank_trials(
        self, question: str, trials: Sequence[Trial], on_usage: UsageSink
    ) -> list[tuple[str, str]]:
        lines = "\n".join(
            f"{t.nct_id} | {', '.join(t.phases) or 'phase not stated'} | {t.title} | "
            f"{', '.join(t.interventions) or 'not stated'} | {t.summary[:400]}"
            for t in trials
        )
        content = f"<trials>\n{lines}\n</trials>\n\n<question>\n{question}\n</question>"
        found = await self._structured("rank_trials", prompts.RANK_TRIALS, content, TrialMatches, on_usage)
        return [(match.nct_id, match.reason) for match in found.trials]

    async def write(
        self, question: str, articles: Sequence[Article], on_usage: UsageSink
    ) -> AsyncIterator[list[Segment]]:
        """Stream the bottom line. Each step yields the whole text so far."""
        content: list[BetaContentBlockParam] = [
            {
                "type": "document",
                "title": article.title,
                "context": f"{study_type(article.pub_types)}, {article.journal}, {article.year}",
                "source": {"type": "text", "media_type": "text/plain", "data": article.abstract},
                "citations": {"enabled": True},
            }
            for article in articles
        ]
        content.append({"type": "text", "text": f"<question>\n{question}\n</question>"})
        message_in: BetaUserMessageParam = {"role": "user", "content": content}
        try:
            async with self.client.beta.messages.stream(
                model=self.answer_model,
                max_tokens=8000,
                system=prompts.WRITE,
                messages=[message_in],
                output_config={"effort": "medium"},
                # If a safety check wrongly declines a medical question, the API retries on another model
                betas=[FALLBACK_BETA],
                fallbacks="default",
                timeout=ANSWER_TIMEOUT,
            ) as stream:
                async for event in stream:
                    if event.type in ("text", "citation"):
                        yield to_segments(stream.current_message_snapshot, articles)
                message = await stream.get_final_message()
        except anthropic.APIError as error:
            log.warning("write failed: %r", error)
            raise ClaudeError(explain(error)) from error
        await on_usage(usage_record("write", message.model, message.usage))
        if message.stop_reason == "refusal":
            raise ClaudeError("Claude declined to answer this question.")
        if message.stop_reason != "end_turn":
            raise ClaudeError("The answer was cut off. Please try again.")
        yield to_segments(message, articles)

    async def _structured[T: BaseModel](
        self, step: str, system: str, content: str, schema: type[T], on_usage: UsageSink
    ) -> T:
        # A reply that does not match the schema is rare, and asking again usually fixes it
        for _ in range(2):
            try:
                reply = await self.client.messages.parse(
                    model=self.helper_model,
                    max_tokens=4000,
                    system=system,
                    messages=[{"role": "user", "content": content}],
                    output_config={"effort": "low"},
                    output_format=schema,
                    timeout=HELPER_TIMEOUT,
                )
            except anthropic.APIError as error:
                log.warning("%s failed: %r", step, error)
                raise ClaudeError(explain(error)) from error
            except ValidationError:
                log.warning("%s returned output that does not match the schema", step)
                continue
            await on_usage(usage_record(step, reply.model, reply.usage))
            if reply.stop_reason == "end_turn" and reply.parsed_output is not None:
                return reply.parsed_output
            log.warning("%s stopped with %s", step, reply.stop_reason)
        raise ClaudeError("Claude could not complete this step. Please try again.")
