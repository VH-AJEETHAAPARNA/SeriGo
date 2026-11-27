"""Strict structured outputs expected from optional agent steps."""

from pydantic import BaseModel, ConfigDict, Field


class AddressParseOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    normalized_address: str = Field(min_length=1)
    uncertain_fields: list[str] = Field(default_factory=list)


class FallbackRankingOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    ranked_option_ids: list[str]
    reasons: dict[str, str]


class EvidenceSummaryOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    summary: str = Field(min_length=1)
    evidence_ids: list[str]
