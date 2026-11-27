"""Seeded synthetic delivery generation; writes only beneath data/generated/."""

import csv
import random
from pathlib import Path

from core.address import assess_address
from core.models import Delivery, Rider


def generate_deliveries(count: int = 30, seed: int = 17) -> list[Delivery]:
    if count < 0:
        raise ValueError("count must not be negative")
    rng = random.Random(seed)
    names = ["Avery Chen", "Jordan Lee", "Sam Patel", "Taylor Kim", "Riley Diaz"]
    streets = ["Oak", "Maple", "Cedar", "Pine", "River"]
    from datetime import date, timedelta

    today = date.today()
    result: list[Delivery] = []
    for index in range(count):
        street = rng.choice(streets)
        number = rng.randint(10, 999)
        day = today + timedelta(days=rng.randint(0, 2))
        result.append(
            Delivery(
                id=f"D-{index + 1:04d}",
                customer_name=rng.choice(names),
                address=assess_address(
                    f"{number} {street} Street, Springfield, ST {rng.randint(10000, 99999)}"
                ),
                latitude=37.7 + rng.random() * 0.2,
                longitude=-122.5 + rng.random() * 0.2,
                service_date=day,
            )
        )
    return result


def generate_riders(count: int = 4) -> list[Rider]:
    return [
        Rider(
            id=f"R-{index + 1:02d}",
            name=f"Rider {index + 1}",
            capacity=10,
            latitude=37.77,
            longitude=-122.42,
        )
        for index in range(count)
    ]


def write_sample_csv(path: Path | None = None, count: int = 12, seed: int = 17) -> Path:
    output = path or Path("data/generated/deliveries.csv")
    output.parent.mkdir(parents=True, exist_ok=True)
    deliveries = generate_deliveries(count, seed)
    with output.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "id", "customer_name", "address", "latitude", "longitude", "service_date"
            ],
        )
        writer.writeheader()
        for delivery in deliveries:
            writer.writerow(
                {
                    "id": delivery.id,
                    "customer_name": delivery.customer_name,
                    "address": delivery.address.raw,
                    "latitude": delivery.latitude,
                    "longitude": delivery.longitude,
                    "service_date": delivery.service_date.isoformat(),
                }
            )
    return output


if __name__ == "__main__":
    print(write_sample_csv())
