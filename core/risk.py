"""Explainable weighted delivery-failure risk scoring."""

from core.models import RiskAssessment


def assess_risk(
    *,
    address_uncertainty: float,
    customer_unavailable: float,
    access_difficulty: float,
    prior_failed_attempts: float,
    weights: tuple[float, float, float, float] = (0.30, 0.25, 0.25, 0.20),
    cutoff: float = 0.65,
) -> RiskAssessment:
    factors = {
        "address_uncertainty": address_uncertainty,
        "customer_unavailable": customer_unavailable,
        "access_difficulty": access_difficulty,
        "prior_failed_attempts": prior_failed_attempts,
    }
    if any(not 0 <= value <= 1 for value in factors.values()):
        raise ValueError("Risk factors must be between 0 and 1")
    if len(weights) != len(factors) or any(weight < 0 for weight in weights):
        raise ValueError("Risk weights must be four non-negative values")
    total_weight = sum(weights)
    if total_weight <= 0:
        raise ValueError("At least one risk weight must be positive")
    score = sum(value * weight for value, weight in zip(factors.values(), weights, strict=True))
    score /= total_weight
    return RiskAssessment(
        score=score,
        factors=factors,
        requires_review=score >= cutoff,
    )
