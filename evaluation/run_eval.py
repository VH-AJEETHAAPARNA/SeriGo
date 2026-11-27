"""Run a small reproducible baseline-versus-planned demo evaluation."""

from pathlib import Path

from core.planner import plan_deliveries
from core.routing import nearest_neighbour_route
from data.generator import generate_deliveries, generate_riders
from evaluation.baseline import baseline_failed_attempt_rate
from evaluation.metrics import route_distance_km


def main() -> None:
    deliveries = generate_deliveries(seed=17)
    riders = generate_riders()
    batches = plan_deliveries(deliveries, riders)
    rider_by_id = {rider.id: rider for rider in riders}
    delivery_by_id = {delivery.id: delivery for delivery in deliveries}
    distances = [
        route_distance_km(
            nearest_neighbour_route(
                [delivery_by_id[item] for item in batch.delivery_ids],
                rider_by_id[batch.rider_id],
            )
        )
        for batch in batches
    ]
    report_dir = Path("evaluation/reports")
    report_dir.mkdir(parents=True, exist_ok=True)
    assigned_count = sum(len(batch.delivery_ids) for batch in batches)
    planned_distance = sum(distances)
    lines = [
        f"{'Metric':<28} {'Baseline':>12} {'Planned':>12}",
        f"{'Failed-attempt rate':<28} "
        f"{baseline_failed_attempt_rate(deliveries):>11.1%} {'n/a':>12}",
        f"{'Assigned deliveries':<28} {0:>12} {assigned_count:>12}",
        f"{'Planned route distance km':<28} {'n/a':>12} {planned_distance:>11.1f}",
        "",
        "Assigned deliveries (each # represents one delivery)",
        f"Baseline |{'#' * 0} {0}",
        f"Planned  |{'#' * assigned_count} {assigned_count}",
    ]
    report = "\n".join(lines)
    print(report)
    (report_dir / "latest.txt").write_text(report + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
