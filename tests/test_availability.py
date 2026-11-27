from datetime import date, time

import pytest

from core.availability import default_window, record_window_change, validate_window
from core.models import AvailabilityWindow


def test_default_window_and_change_history():
    day = date(2026, 11, 25)
    initial = default_window(day)
    updated = AvailabilityWindow(day=day, start=time(11), end=time(15))
    assert initial.start == time(9)
    assert record_window_change([initial], updated) == [initial, updated]


def test_window_rejects_non_increasing_bounds():
    invalid = AvailabilityWindow(day=date(2026, 11, 25), start=time(17), end=time(9))
    with pytest.raises(ValueError, match="before"):
        validate_window(invalid)
