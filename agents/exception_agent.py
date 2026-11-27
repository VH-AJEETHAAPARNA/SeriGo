"""Optional evidence summarizer; it never makes review decisions."""

from pathlib import Path

from agents.base import GuardedAgent
from agents.llm_client import generate
from agents.schemas import EvidenceSummaryOutput

_PROMPT = Path(__file__).parent / "prompts" / "exception.txt"


def summarize_evidence(evidence: list[str]) -> EvidenceSummaryOutput:
    prompt = _PROMPT.read_text(encoding="utf-8").replace(
        "{{evidence}}", "\n".join(f"- {item}" for item in evidence)
    )
    return GuardedAgent(max_steps=1).run(
        lambda: generate(prompt), EvidenceSummaryOutput
    )
