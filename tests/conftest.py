from datetime import date

import pytest

from core.address import assess_address
from core.models import Delivery


@pytest.fixture
def delivery_factory():
    def build(identifier: str, latitude: float = 37.77, longitude: float = -122.42) -> Delivery:
        return Delivery(
            id=identifier,
            customer_name="Demo Customer",
            address=assess_address("123 Oak Street, Springfield, ST"),
            latitude=latitude,
            longitude=longitude,
            service_date=date(2026, 11, 25),
        )

    return build
