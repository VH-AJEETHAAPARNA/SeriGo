"""Attempt outcomes and the primary-to-secondary delivery rules.

Rules:
- The secondary address is used only if the customer consented at booking
  AND confirmed it on the delivery day itself.
- If the primary address fails and a confirmed secondary exists, the next
  attempt goes to the secondary address.
- If the primary address fails and no secondary is confirmed, the fallback
  ladder applies.
- If the secondary attempt also fails, the delivery is recorded as a loss.
"""

from datetime import date
from enum import Enum

from core.models import Delivery, DeliveryStatus


class AddressUsed(str, Enum):
    PRIMARY = "primary"
    SECONDARY = "secondary"


class AttemptOutcome(str, Enum):
    DELIVERED = "delivered"
    NOT_AVAILABLE = "not_available"


class NextStep(str, Enum):
    CLOSED = "closed"
    TRY_SECONDARY = "try_secondary"
    FALLBACK = "fallback"
    LOST = "lost"


def secondary_ready(delivery: Delivery, on: date, min_quality: float) -> bool:
    """True when the secondary address may be used on the given day."""
    return (
        delivery.secondary_address is not None
        and delivery.secondary_consent
        and delivery.secondary_confirmed_on == on
        and delivery.secondary_address.quality_score >= min_quality
    )


def confirm_secondary(delivery: Delivery, today: date) -> Delivery:
    """Record the customer's same-day confirmation of the secondary address."""
    if delivery.secondary_address is None:
        raise ValueError("This booking has no secondary address")
    if not delivery.secondary_consent:
        raise ValueError("The customer did not consent to a secondary address")
    if today != delivery.service_date:
        raise ValueError("The secondary address must be confirmed on the delivery day")
    return delivery.model_copy(update={"secondary_confirmed_on": today})


def record_attempt(
    delivery: Delivery,
    outcome: AttemptOutcome,
    address_used: AddressUsed,
    today: date,
    min_quality: float,
) -> tuple[Delivery, NextStep]:
    """Apply one delivery attempt and return the updated delivery and next step."""
    if delivery.status in {DeliveryStatus.DELIVERED, DeliveryStatus.LOST}:
        raise ValueError("This delivery is already closed")
    if address_used is AddressUsed.SECONDARY and not secondary_ready(delivery, today, min_quality):
        raise ValueError("The secondary address is not confirmed for this delivery day")

    attempts = delivery.attempts + 1
    if outcome is AttemptOutcome.DELIVERED:
        updated = delivery.model_copy(
            update={"status": DeliveryStatus.DELIVERED, "attempts": attempts}
        )
        return updated, NextStep.CLOSED

    if address_used is AddressUsed.SECONDARY:
        lost = delivery.model_copy(
            update={
                "status": DeliveryStatus.LOST,
                "attempts": attempts,
                "secondary_attempted": True,
            }
        )
        return lost, NextStep.LOST

    failed = delivery.model_copy(update={"status": DeliveryStatus.FAILED, "attempts": attempts})
    if secondary_ready(delivery, today, min_quality):
        return failed, NextStep.TRY_SECONDARY
    return failed, NextStep.FALLBACK
