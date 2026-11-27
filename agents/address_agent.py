"""Optional address-parsing step; deterministic address checks remain authoritative."""

from pathlib import Path

from agents.base import GuardedAgent
from agents.llm_client import generate
from agents.schemas import AddressParseOutput

_PROMPT = Path(__file__).parent / "prompts" / "address.txt"


def parse_address(raw: str) -> AddressParseOutput:
    prompt = _PROMPT.read_text(encoding="utf-8").replace("{{address}}", raw)
    return GuardedAgent(max_steps=1).run(lambda: generate(prompt), AddressParseOutput)
