import pytest

from core.risk import assess_risk


def test_weighted_risk_score_and_cutoff():
    result = assess_risk(
        address_uncertainty=1,
        customer_unavailable=0,
        access_difficulty=0,
        prior_failed_attempts=0,
    )
    assert result.score == pytest.approx(0.3)
    assert not result.requires_review


def test_risk_rejects_out_of_range_factor():
    with pytest.raises(ValueError):
        assess_risk(
            address_uncertainty=2,
            customer_unavailable=0,
            access_difficulty=0,
            prior_failed_attempts=0,
        )
