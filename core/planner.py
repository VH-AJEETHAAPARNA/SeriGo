"""Stable, capacity-aware delivery batching and rider assignment."""

from collections import defaultdict
from datetime import date

from core.models import Delivery, DeliveryBatch, DeliveryStatus, Rider


def plan_deliveries(
    deliveries: list[Delivery],
    riders: list[Rider],
) -> list[DeliveryBatch]:
    available = sorted((r for r in riders if r.available), key=lambda r: r.id)
    if not available:
        return []

    grouped: dict[date, list[Delivery]] = defaultdict(list)
    for delivery in deliveries:
        if delivery.status in {DeliveryStatus.BOOKED, DeliveryStatus.PLANNED}:
            grouped[delivery.service_date].append(delivery)

    batches: list[DeliveryBatch] = []
    for service_date, day_deliveries in sorted(grouped.items()):
        day_deliveries.sort(key=lambda delivery: delivery.id)
        cursor = 0
        for rider in available:
            assigned = day_deliveries[cursor : cursor + rider.capacity]
            cursor += len(assigned)
            if not assigned:
                break
            batch_id = f"{service_date.isoformat()}-{rider.id}"
            batches.append(
                DeliveryBatch(
                    id=batch_id,
                    rider_id=rider.id,
                    service_date=service_date,
                    delivery_ids=[delivery.id for delivery in assigned],
                )
            )
        # Unassigned deliveries are intentionally not silently assigned beyond capacity.
    return batches


def assign_batches(
    deliveries: list[Delivery],
    batches: list[DeliveryBatch],
) -> list[Delivery]:
    assignments = {
        delivery_id: (batch.id, batch.rider_id)
        for batch in batches
        for delivery_id in batch.delivery_ids
    }
    return [
        delivery.model_copy(
            update={
                "batch_id": assignments[delivery.id][0],
                "rider_id": assignments[delivery.id][1],
                "status": DeliveryStatus.PLANNED,
            }
        )
        if delivery.id in assignments
        else delivery
        for delivery in deliveries
    ]
