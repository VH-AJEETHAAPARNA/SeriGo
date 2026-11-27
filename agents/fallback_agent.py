"""Optional fallback ranking; it can rank choices but cannot create or approve them."""

from pathlib import Path

from agents.base import GuardedAgent
from agents.llm_client import generate
from agents.schemas import FallbackRankingOutput

_PROMPT = Path(__file__).parent / "prompts" / "fallback.txt"


def rank_fallbacks(option_ids: list[str], customer_context: str) -> FallbackRankingOutput:
    prompt = _PROMPT.read_text(encoding="utf-8")
    prompt = prompt.replace("{{options}}", ", ".join(option_ids))
    prompt = prompt.replace("{{context}}", customer_context)
    return GuardedAgent(max_steps=1).run(
        lambda: generate(prompt), FallbackRankingOutput
    )
