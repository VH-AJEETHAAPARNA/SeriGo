from core.models import DeliveryStatus, Rider
from core.planner import assign_batches, plan_deliveries


def test_plans_with_rider_capacity_and_stable_order(delivery_factory):
    deliveries = [delivery_factory(f"D-{index}") for index in range(3)]
    rider = Rider(id="R-1", name="Rider", capacity=2, latitude=37.7, longitude=-122.4)
    batches = plan_deliveries(deliveries, [rider])
    assert [batch.delivery_ids for batch in batches] == [["D-0", "D-1"]]
    planned = assign_batches(deliveries, batches)
    assert [item.status for item in planned] == [
        DeliveryStatus.PLANNED,
        DeliveryStatus.PLANNED,
        DeliveryStatus.BOOKED,
    ]


def test_no_available_rider_produces_no_batches(delivery_factory):
    delivery = delivery_factory("D-1")
    rider = Rider(
        id="R-1",
        name="Offline",
        capacity=3,
        latitude=37.7,
        longitude=-122.4,
        available=False,
    )
    assert plan_deliveries([delivery], [rider]) == []
