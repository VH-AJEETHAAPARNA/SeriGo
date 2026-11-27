"""Address normalization and deterministic quality checks."""

import re

from core.models import Address

_WHITESPACE = re.compile(r"\s+")
_REPEATED_PUNCTUATION = re.compile(r"([,.;])\1+")


def normalize_address(raw: str) -> str:
    value = _WHITESPACE.sub(" ", raw.strip())
    value = _REPEATED_PUNCTUATION.sub(r"\1", value)
    return value.strip(" ,")


def score_address(raw: str) -> float:
    normalized = normalize_address(raw)
    if not normalized:
        return 0.0
    words = normalized.split()
    score = 0.25
    if any(char.isdigit() for char in normalized):
        score += 0.25
    if len(words) >= 3:
        score += 0.20
    if "," in normalized:
        score += 0.15
    if len(normalized) >= 12:
        score += 0.15
    return min(score, 1.0)


def assess_address(raw: str) -> Address:
    normalized = normalize_address(raw)
    flags: list[str] = []
    if not normalized:
        flags.append("empty")
    if not any(char.isdigit() for char in normalized):
        flags.append("missing_street_number")
    if len(normalized.split()) < 3:
        flags.append("possibly_incomplete")
    return Address(
        raw=raw,
        normalized=normalized,
        quality_score=score_address(raw),
        flags=flags,
    )
