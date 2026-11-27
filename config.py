"""Application configuration loaded from environment variables."""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    max_delivery_attempts: int = 3
    address_review_cutoff: float = 0.65
    risk_review_cutoff: float = 0.65
    random_seed: int = 17
    risk_weights: tuple[float, float, float, float] = (0.30, 0.25, 0.25, 0.20)
    llm_provider: str = "none"
    database_path: Path = Path("data/serigo.db")
    evidence_path: Path = Path("data/generated/evidence")


def load_settings() -> Settings:
    provider = os.getenv("SERIGO_LLM_PROVIDER", "none").strip().lower()
    if provider not in {"none", "gemini", "claude"}:
        raise ValueError("SERIGO_LLM_PROVIDER must be none, gemini, or claude")
    return Settings(
        llm_provider=provider,
        database_path=Path(os.getenv("SERIGO_DATABASE_PATH", "data/serigo.db")),
        evidence_path=Path(os.getenv("SERIGO_EVIDENCE_PATH", "data/generated/evidence")),
    )


settings = load_settings()
