"""Simulated customer messages.

Nothing here sends a real WhatsApp message, SMS, or call. Each message is built
from a fixed template and stored as an audit event, so the demo can show what
the customer would receive without any external account or cost.
"""

from uuid import uuid4

from core.models import AuditEvent

CHANNEL = "simulated_whatsapp"
NOTIFICATION_ENTITY = "notification"

TEMPLATES: dict[str, str] = {
    "booking_confirmed": "Hi {name}, your delivery {delivery_id} is booked for {service_date}.",
    "secondary_confirmed": (
        "Thanks. The secondary address for {delivery_id} is confirmed for today's delivery."
    ),
    "try_secondary": (
        "We missed you at your address for {delivery_id}. "
        "The next attempt goes to your confirmed secondary address."
    ),
    "fallback_offer": (
        "We missed you for {delivery_id}. Reply with an option: "
        "reschedule, safe drop, or pickup point."
    ),
    "lost": (
        "We could not deliver {delivery_id} at either address. "
        "A reviewer will contact you about next steps."
    ),
    "exception_decided": "Your exception for {delivery_id} was {decision}. {note}",
}


def build_message(kind: str, **fields: str) -> str:
    """Fill the template for a message kind. Raises KeyError for unknown kinds."""
    return TEMPLATES[kind].format(**fields)


def build_event(delivery_id: str, kind: str, **fields: str) -> AuditEvent:
    """Create the audit event that records a simulated message."""
    text = build_message(kind, delivery_id=delivery_id, **fields)
    return AuditEvent(
        id=uuid4().hex,
        entity_type=NOTIFICATION_ENTITY,
        entity_id=delivery_id,
        action=kind,
        details={"channel": CHANNEL, "text": text},
    )
