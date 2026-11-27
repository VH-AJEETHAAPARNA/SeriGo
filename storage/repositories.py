"""Small repository functions for typed deliveries, riders, exceptions, and audit events."""

import json
import sqlite3

from core.models import (
    Address,
    AuditEvent,
    AvailabilityWindow,
    Delivery,
    ExceptionRecord,
    Rider,
)


def save_delivery(connection: sqlite3.Connection, delivery: Delivery) -> None:
    connection.execute(
        """INSERT OR REPLACE INTO deliveries
        (id, customer_name, address_json, latitude, longitude, service_date,
         window_json, status, attempts, rider_id, batch_id,
         secondary_address_json, secondary_consent, secondary_confirmed_on,
         secondary_attempted, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            delivery.id,
            delivery.customer_name,
            delivery.address.model_dump_json(),
            delivery.latitude,
            delivery.longitude,
            delivery.service_date.isoformat(),
            delivery.window.model_dump_json() if delivery.window else None,
            delivery.status.value,
            delivery.attempts,
            delivery.rider_id,
            delivery.batch_id,
            delivery.secondary_address.model_dump_json() if delivery.secondary_address else None,
            int(delivery.secondary_consent),
            delivery.secondary_confirmed_on.isoformat()
            if delivery.secondary_confirmed_on
            else None,
            int(delivery.secondary_attempted),
            delivery.created_at.isoformat(),
        ),
    )
    connection.commit()


def list_deliveries(connection: sqlite3.Connection) -> list[Delivery]:
    rows = connection.execute("SELECT * FROM deliveries ORDER BY service_date, id")
    return [
        Delivery(
            id=row["id"],
            customer_name=row["customer_name"],
            address=Address.model_validate_json(row["address_json"]),
            latitude=row["latitude"],
            longitude=row["longitude"],
            service_date=row["service_date"],
            window=(
                AvailabilityWindow.model_validate_json(row["window_json"])
                if row["window_json"]
                else None
            ),
            status=row["status"],
            attempts=row["attempts"],
            rider_id=row["rider_id"],
            batch_id=row["batch_id"],
            secondary_address=(
                Address.model_validate_json(row["secondary_address_json"])
                if row["secondary_address_json"]
                else None
            ),
            secondary_consent=bool(row["secondary_consent"]),
            secondary_confirmed_on=row["secondary_confirmed_on"],
            secondary_attempted=bool(row["secondary_attempted"]),
            created_at=row["created_at"],
        )
        for row in rows
    ]


def save_rider(connection: sqlite3.Connection, rider: Rider) -> None:
    connection.execute(
        """INSERT OR REPLACE INTO riders
        (id, name, capacity, latitude, longitude, available) VALUES (?, ?, ?, ?, ?, ?)""",
        (
            rider.id,
            rider.name,
            rider.capacity,
            rider.latitude,
            rider.longitude,
            int(rider.available),
        ),
    )
    connection.commit()


def save_exception(connection: sqlite3.Connection, record: ExceptionRecord) -> None:
    connection.execute(
        """INSERT OR REPLACE INTO exceptions (id, delivery_id, record_json)
        VALUES (?, ?, ?)""",
        (record.id, record.delivery_id, record.model_dump_json()),
    )
    connection.commit()


def list_exceptions(connection: sqlite3.Connection) -> list[ExceptionRecord]:
    rows = connection.execute("SELECT record_json FROM exceptions ORDER BY id")
    return [ExceptionRecord.model_validate_json(row["record_json"]) for row in rows]


def list_events(connection: sqlite3.Connection, entity_type: str) -> list[AuditEvent]:
    rows = connection.execute(
        "SELECT * FROM audit_events WHERE entity_type = ? ORDER BY occurred_at",
        (entity_type,),
    )
    return [
        AuditEvent(
            id=row["id"],
            entity_type=row["entity_type"],
            entity_id=row["entity_id"],
            action=row["action"],
            details=json.loads(row["details_json"]),
            occurred_at=row["occurred_at"],
        )
        for row in rows
    ]


def save_event(connection: sqlite3.Connection, event: AuditEvent) -> None:
    connection.execute(
        """INSERT INTO audit_events
        (id, entity_type, entity_id, action, details_json, occurred_at)
        VALUES (?, ?, ?, ?, ?, ?)""",
        (
            event.id,
            event.entity_type,
            event.entity_id,
            event.action,
            json.dumps(event.details),
            event.occurred_at.isoformat(),
        ),
    )
    connection.commit()
