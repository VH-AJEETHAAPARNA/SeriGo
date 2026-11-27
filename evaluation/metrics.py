"""Comparable delivery planning metrics."""

from core.models import Delivery, RouteStop


def failed_attempt_rate(deliveries: list[Delivery]) -> float:
    if not deliveries:
        return 0.0
    return sum(delivery.attempts > 0 for delivery in deliveries) / len(deliveries)


def route_distance_km(route: list[RouteStop]) -> float:
    return sum(stop.distance_from_previous_km for stop in route)
