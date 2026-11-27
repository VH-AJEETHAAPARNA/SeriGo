"""Customer booking, secondary address consent, and same-day confirmation."""

import sqlite3
from datetime import date
from uuid import uuid4

import streamlit as st

from core.address import assess_address
from core.delivery_flow import confirm_secondary
from core.fallback import choose_fallback
from core.models import Delivery, DeliveryStatus, FallbackOption
from core.notifications import NOTIFICATION_ENTITY, build_event
from storage.repositories import list_deliveries, list_events, save_delivery, save_event


def render(connection: sqlite3.Connection) -> None:
    st.subheader("Book a delivery")
    with st.form("booking"):
        name = st.text_input("Customer name")
        address = st.text_input("Delivery address")
        secondary = st.text_input(
            "Secondary address (optional)",
            help="Used only if you are unavailable at the primary address "
            "and you confirm it on the delivery day.",
        )
        consent = st.checkbox(
            "I agree the courier may deliver to my secondary address if I am "
            "unavailable, and I will confirm it on the delivery day."
        )
        latitude = st.number_input("Latitude", value=37.7749, format="%.5f")
        longitude = st.number_input("Longitude", value=-122.4194, format="%.5f")
        service_date = st.date_input("Service date", value=date.today())
        submitted = st.form_submit_button("Book delivery")

    if submitted:
        if not name.strip() or not address.strip():
            st.error("Enter a customer name and address.")
        elif secondary.strip() and not consent:
            st.error("Tick the consent box to add a secondary address.")
        else:
            has_secondary = bool(secondary.strip())
            delivery = Delivery(
                id=f"D-{uuid4().hex[:8]}",
                customer_name=name.strip(),
                address=assess_address(address),
                latitude=latitude,
                longitude=longitude,
                service_date=service_date,
                secondary_address=assess_address(secondary) if has_secondary else None,
                secondary_consent=has_secondary and consent,
            )
            save_delivery(connection, delivery)
            save_event(
                connection,
                build_event(
                    delivery.id,
                    "booking_confirmed",
                    name=delivery.customer_name,
                    service_date=delivery.service_date.isoformat(),
                ),
            )
            st.success(f"Delivery {delivery.id} booked.")
            if delivery.address.flags:
                st.warning(f"Address needs a quick check: {', '.join(delivery.address.flags)}")

    st.divider()
    st.subheader("Confirm secondary address (delivery day only)")
    eligible = [
        item
        for item in list_deliveries(connection)
        if item.secondary_address is not None
        and item.secondary_consent
        and item.status not in {DeliveryStatus.DELIVERED, DeliveryStatus.LOST}
    ]
    if not eligible:
        st.info("No open bookings have a secondary address.")
    else:
        chosen_id = st.selectbox("Booking", [item.id for item in eligible], key="confirm_id")
        target = next(item for item in eligible if item.id == chosen_id)
        secondary_text = target.secondary_address.raw if target.secondary_address else ""
        st.write(f"Secondary address: {secondary_text}")
        if target.secondary_confirmed_on == target.service_date:
            st.success("Already confirmed for this delivery day.")
        elif st.button("Confirm secondary address for today"):
            try:
                updated = confirm_secondary(target, date.today())
            except ValueError as error:
                st.error(str(error))
            else:
                save_delivery(connection, updated)
                save_event(connection, build_event(updated.id, "secondary_confirmed"))
                st.success("Secondary address confirmed for today's delivery.")

    st.divider()
    st.subheader("Fallback offer preview")
    options = [
        FallbackOption(id="reschedule", label="Reschedule", description="Choose another day"),
        FallbackOption(id="safe_drop", label="Safe drop", description="Leave in a safe place"),
        FallbackOption(
            id="pickup", label="Pickup point", description="Collect from a nearby point"
        ),
    ]
    chosen = choose_fallback(options, st.selectbox("Preferred option", [o.id for o in options]))
    if chosen:
        st.info(f"{chosen.label}: {chosen.description}")

    st.divider()
    st.subheader("Customer messages (simulated WhatsApp)")
    st.caption("Nothing is sent to a real phone. These are the messages a customer would receive.")
    log = list_events(connection, NOTIFICATION_ENTITY)
    if not log:
        st.info("No messages yet.")
    else:
        st.dataframe(
            [
                {
                    "Delivery": event.entity_id,
                    "Event": event.action,
                    "Message": str(event.details.get("text", "")),
                }
                for event in reversed(log)
            ],
            use_container_width=True,
        )
