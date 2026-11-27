"""Audit-event construction."""

from uuid import uuid4

from core.models import AuditEvent


def create_event(
    entity_type: str,
    entity_id: str,
    action: str,
    details: dict[str, str | int | float | bool | None] | None = None,
) -> AuditEvent:
    return AuditEvent(
        id=str(uuid4()),
        entity_type=entity_type,
        entity_id=entity_id,
        action=action,
        details=details or {},
    )
