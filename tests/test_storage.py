from datetime import date

from storage.db import connect, initialize
from storage.repositories import list_deliveries, save_delivery


def test_delivery_round_trip_includes_address_and_optional_window(tmp_path, delivery_factory):
    database = connect(tmp_path / "serigo.db")
    initialize(database)
    original = delivery_factory("D-1")

    save_delivery(database, original)

    assert list_deliveries(database) == [original]
    database.close()


def test_delivery_round_trip_preserves_window(tmp_path, delivery_factory):
    from datetime import time

    from core.models import AvailabilityWindow

    database = connect(tmp_path / "serigo.db")
    initialize(database)
    original = delivery_factory("D-1").model_copy(
        update={"window": AvailabilityWindow(day=date(2026, 11, 25), start=time(10), end=time(12))}
    )
    save_delivery(database, original)

    assert list_deliveries(database) == [original]
    database.close()
