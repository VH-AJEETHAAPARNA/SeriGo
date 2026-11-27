"""Nearest-neighbour route ordering using a haversine distance estimate."""

from math import asin, cos, radians, sin, sqrt

from core.models import Delivery, Rider, RouteStop

_EARTH_RADIUS_KM = 6371.0


def distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    d_lat = radians(lat2 - lat1)
    d_lon = radians(lon2 - lon1)
    value = sin(d_lat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(d_lon / 2) ** 2
    return 2 * _EARTH_RADIUS_KM * asin(sqrt(value))


def nearest_neighbour_route(
    deliveries: list[Delivery],
    rider: Rider,
) -> list[RouteStop]:
    remaining = {delivery.id: delivery for delivery in deliveries}
    latitude, longitude = rider.latitude, rider.longitude
    route: list[RouteStop] = []
    while remaining:
        next_delivery = min(
            remaining.values(),
            key=lambda delivery: (
                distance_km(latitude, longitude, delivery.latitude, delivery.longitude),
                delivery.id,
            ),
        )
        distance = distance_km(latitude, longitude, next_delivery.latitude, next_delivery.longitude)
        route.append(
            RouteStop(
                delivery_id=next_delivery.id,
                sequence=len(route) + 1,
                distance_from_previous_km=distance,
            )
        )
        latitude, longitude = next_delivery.latitude, next_delivery.longitude
        del remaining[next_delivery.id]
    return route
