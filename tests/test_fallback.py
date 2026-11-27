from core.fallback import can_attempt_delivery, choose_fallback
from core.models import FallbackOption


def test_fallback_prefers_requested_available_option():
    choices = [
        FallbackOption(id="b", label="B", description="B"),
        FallbackOption(id="a", label="A", description="A", available=False),
    ]
    assert choose_fallback(choices, "b").id == "b"


def test_attempt_limit_is_enforced():
    assert can_attempt_delivery(2, 3)
    assert not can_attempt_delivery(3, 3)
