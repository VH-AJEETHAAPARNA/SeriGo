"""Simple baseline metrics without batching or fallback handling."""

from core.models import Delivery


def baseline_failed_attempt_rate(deliveries: list[Delivery]) -> float:
    if not deliveries:
        return 0.0
    return sum(delivery.attempts > 0 for delivery in deliveries) / len(deliveries)
