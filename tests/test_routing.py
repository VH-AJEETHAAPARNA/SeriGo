from core.models import Rider
from core.routing import distance_km, nearest_neighbour_route


def test_distance_is_zero_for_same_coordinates():
    assert distance_km(1, 2, 1, 2) == 0


def test_nearest_neighbour_is_deterministic(delivery_factory):
    rider = Rider(id="R-1", name="Rider", latitude=37.7, longitude=-122.4)
    deliveries = [
        delivery_factory("far", 37.9, -122.4),
        delivery_factory("near", 37.71, -122.4),
    ]
    route = nearest_neighbour_route(deliveries, rider)
    assert [stop.delivery_id for stop in route] == ["near", "far"]
