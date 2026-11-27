"""Dispatch board with deterministic planning and route previews."""

import sqlite3
from datetime import date

import streamlit as st

from config import settings
from core.delivery_flow import AddressUsed, AttemptOutcome, NextStep, record_attempt
from core.models import DeliveryStatus, Rider
from core.notifications import build_event
from core.planner import assign_batches, plan_deliveries
from core.risk import assess_risk
from core.routing import nearest_neighbour_route
from storage.repositories import list_deliveries, save_delivery, save_event

_MESSAGE_KINDS = {
    NextStep.TRY_SECONDARY: "try_secondary",
    NextStep.FALLBACK: "fallback_offer",
    NextStep.LOST: "lost",
}

_NEXT_STEP_MESSAGES = {
    NextStep.CLOSED: "Delivered. The order is closed.",
    NextStep.TRY_SECONDARY: (
        "Primary address missed. The secondary address is confirmed for today, "
        "so the next attempt goes there."
    ),
    NextStep.FALLBACK: (
        "Primary address missed and no secondary address is confirmed. "
        "Offer the fallback options to the customer."
    ),
    NextStep.LOST: (
        "Not delivered at either address. Recorded as a loss; a human reviewer decides any refund."
    ),
}


def render(connection: sqlite3.Connection, riders: list[Rider]) -> None:
    st.subheader("Dispatch planner")
    deliveries = list_deliveries(connection)
    if st.button("Plan deliveries", type="primary"):
        batches = plan_deliveries(deliveries, riders)
        planned = assign_batches(deliveries, batches)
        assigned_ids = {delivery_id for batch in batches for delivery_id in batch.delivery_ids}
        for delivery in planned:
            if delivery.batch_id:
                save_delivery(connection, delivery)
                st.write(f"{delivery.id} → rider {delivery.rider_id}, batch {delivery.batch_id}")
        unassigned = sum(
            item.status.value in {"booked", "planned"} and item.id not in assigned_ids
            for item in deliveries
        )
        if unassigned:
            st.warning(f"{unassigned} eligible delivery(ies) remain unassigned due to capacity.")
        if not batches:
            st.info("No eligible deliveries or available riders.")
    if deliveries:
        st.dataframe(
            [
                {
                    "ID": item.id,
                    "Customer": item.customer_name,
                    "Date": item.service_date,
                    "Status": item.status.value,
                    "Address score": item.address.quality_score,
                }
                for item in deliveries
            ],
            use_container_width=True,
        )
        for item in deliveries:
            risk = assess_risk(
                address_uncertainty=1 - item.address.quality_score,
                customer_unavailable=0.3,
                access_difficulty=0.2,
                prior_failed_attempts=min(item.attempts / settings.max_delivery_attempts, 1),
                weights=settings.risk_weights,
                cutoff=settings.risk_review_cutoff,
            )
            if risk.requires_review:
                st.warning(f"{item.id}: elevated delivery risk ({risk.score:.0%})")
    if deliveries and riders:
        rider = riders[0]
        route = nearest_neighbour_route(deliveries[:8], rider)
        st.caption("Sample nearest-neighbour route: " + " → ".join(s.delivery_id for s in route))

    st.divider()
    st.subheader("Record attempt")
    open_deliveries = [
        item
        for item in deliveries
        if item.status not in {DeliveryStatus.DELIVERED, DeliveryStatus.LOST}
    ]
    if not open_deliveries:
        st.info("No open deliveries to record an attempt for.")
        return
    chosen_id = st.selectbox("Delivery", [item.id for item in open_deliveries], key="attempt_id")
    chosen = next(item for item in open_deliveries if item.id == chosen_id)
    address_choice = st.radio(
        "Address attempted",
        [address.value for address in AddressUsed],
        horizontal=True,
        key="attempt_address",
    )
    outcome_choice = st.radio(
        "Outcome",
        [outcome.value for outcome in AttemptOutcome],
        horizontal=True,
        key="attempt_outcome",
    )
    if st.button("Save attempt"):
        try:
            updated, next_step = record_attempt(
                chosen,
                AttemptOutcome(outcome_choice),
                AddressUsed(address_choice),
                date.today(),
                settings.address_review_cutoff,
            )
        except ValueError as error:
            st.error(str(error))
        else:
            save_delivery(connection, updated)
            st.write(f"Status: {updated.status.value}. {_NEXT_STEP_MESSAGES[next_step]}")
            kind = _MESSAGE_KINDS.get(next_step)
            if kind is not None:
                save_event(connection, build_event(updated.id, kind))
