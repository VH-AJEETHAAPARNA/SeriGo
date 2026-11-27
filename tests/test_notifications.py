import pytest

from core.notifications import CHANNEL, NOTIFICATION_ENTITY, build_event, build_message
from storage.db import connect, initialize
from storage.repositories import list_events, save_event


def test_message_fills_template_fields():
    text = build_message("try_secondary", delivery_id="D-1")

    assert "D-1" in text
    assert "secondary" in text


def test_unknown_message_kind_is_rejected():
    with pytest.raises(KeyError):
        build_message("send_refund", delivery_id="D-1")


def test_event_records_text_and_simulated_channel():
    event = build_event("D-1", "lost")

    assert event.entity_type == NOTIFICATION_ENTITY
    assert event.entity_id == "D-1"
    assert event.details["channel"] == CHANNEL
    assert "D-1" in str(event.details["text"])


def test_message_log_round_trip(tmp_path):
    database = connect(tmp_path / "serigo.db")
    initialize(database)
    save_event(database, build_event("D-1", "fallback_offer"))
    save_event(database, build_event("D-2", "lost"))

    events = list_events(database, NOTIFICATION_ENTITY)

    assert [event.entity_id for event in events] == ["D-1", "D-2"]
    assert events[0].action == "fallback_offer"
    database.close()
