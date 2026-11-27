"""Deterministic fallback offer selection and attempt-limit enforcement."""

from core.models import FallbackOption


def fallback_ladder(options: list[FallbackOption]) -> list[FallbackOption]:
    return sorted(
        (option for option in options if option.available),
        key=lambda option: option.id,
    )


def choose_fallback(
    options: list[FallbackOption],
    preferred_option_id: str | None = None,
) -> FallbackOption | None:
    available = fallback_ladder(options)
    if preferred_option_id is not None:
        match = next((option for option in available if option.id == preferred_option_id), None)
        if match is not None:
            return match
    return available[0] if available else None


def can_attempt_delivery(attempts: int, limit: int = 3) -> bool:
    if attempts < 0 or limit < 1:
        raise ValueError("Attempts must be non-negative and limit must be positive")
    return attempts < limit
