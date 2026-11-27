"""Availability windows and change history helpers."""

from datetime import date, time

from core.models import AvailabilityWindow


def default_window(day: date) -> AvailabilityWindow:
    return AvailabilityWindow(day=day, start=time(9), end=time(17))


def validate_window(window: AvailabilityWindow) -> AvailabilityWindow:
    if window.start >= window.end:
        raise ValueError("Availability window start must be before end")
    return window


def record_window_change(
    history: list[AvailabilityWindow],
    replacement: AvailabilityWindow,
) -> list[AvailabilityWindow]:
    validate_window(replacement)
    return [*history, replacement]
