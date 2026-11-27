from datetime import date

import pytest

from core.address import assess_address
from core.delivery_flow import (
    AddressUsed,
    AttemptOutcome,
    NextStep,
    confirm_secondary,
    record_attempt,
)
from core.models import DeliveryStatus

DAY = date(2026, 11, 25)


@pytest.fixture
def with_secondary(delivery_factory):
    return delivery_factory("D-1").model_copy(
        update={
            "secondary_address": assess_address("9 Lake View, Springfield, ST"),
            "secondary_consent": True,
        }
    )


def test_missed_primary_with_confirmed_secondary_goes_to_secondary(with_secondary):
    confirmed = with_secondary.model_copy(update={"secondary_confirmed_on": DAY})

    updated, step = record_attempt(
        confirmed, AttemptOutcome.NOT_AVAILABLE, AddressUsed.PRIMARY, DAY, 0.0
    )

    assert step is NextStep.TRY_SECONDARY
    assert updated.status is DeliveryStatus.FAILED
    assert updated.attempts == 1


def test_missed_primary_without_confirmation_goes_to_fallback(with_secondary):
    updated, step = record_attempt(
        with_secondary, AttemptOutcome.NOT_AVAILABLE, AddressUsed.PRIMARY, DAY, 0.0
    )

    assert step is NextStep.FALLBACK
    assert updated.secondary_attempted is False


def test_secondary_attempt_requires_confirmation(with_secondary):
    with pytest.raises(ValueError, match="not confirmed"):
        record_attempt(with_secondary, AttemptOutcome.DELIVERED, AddressUsed.SECONDARY, DAY, 0.0)


def test_missed_secondary_is_recorded_as_a_loss(with_secondary):
    confirmed = with_secondary.model_copy(update={"secondary_confirmed_on": DAY})

    updated, step = record_attempt(
        confirmed, AttemptOutcome.NOT_AVAILABLE, AddressUsed.SECONDARY, DAY, 0.0
    )

    assert step is NextStep.LOST
    assert updated.status is DeliveryStatus.LOST
    assert updated.secondary_attempted is True


def test_delivered_closes_the_order(with_secondary):
    updated, step = record_attempt(
        with_secondary, AttemptOutcome.DELIVERED, AddressUsed.PRIMARY, DAY, 0.0
    )

    assert step is NextStep.CLOSED
    assert updated.status is DeliveryStatus.DELIVERED


def test_closed_delivery_cannot_take_more_attempts(with_secondary):
    closed = with_secondary.model_copy(update={"status": DeliveryStatus.LOST})

    with pytest.raises(ValueError, match="already closed"):
        record_attempt(closed, AttemptOutcome.DELIVERED, AddressUsed.PRIMARY, DAY, 0.0)


def test_confirmation_only_on_delivery_day(with_secondary):
    with pytest.raises(ValueError, match="delivery day"):
        confirm_secondary(with_secondary, date(2026, 11, 24))


def test_confirmation_requires_consent(delivery_factory):
    no_consent = delivery_factory("D-2").model_copy(
        update={"secondary_address": assess_address("9 Lake View, Springfield, ST")}
    )

    with pytest.raises(ValueError, match="consent"):
        confirm_secondary(no_consent, DAY)


def test_confirmation_on_delivery_day_is_recorded(with_secondary):
    confirmed = confirm_secondary(with_secondary, DAY)

    assert confirmed.secondary_confirmed_on == DAY
