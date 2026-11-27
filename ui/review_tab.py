"""Human review queue for evidence-backed delivery exceptions."""

import sqlite3

import streamlit as st

from config import settings
from core.evidence import store_evidence
from core.exceptions import decide_exception, validate_exception_evidence
from core.models import ExceptionRecord, ReviewState
from core.notifications import build_event
from storage.repositories import list_deliveries, list_exceptions, save_event, save_exception


def render(connection: sqlite3.Connection) -> None:
    st.subheader("Exception review")
    st.caption(
        "Decisions are made by a human reviewer. "
        "Evidence must be an uploaded PDF, JPG, or PNG document."
    )
    delivery_id = st.text_input("Delivery ID").strip()
    reason = st.text_input("Exception reason")
    notes = st.text_area("Notes on the evidence (optional)")
    uploads = st.file_uploader(
        "Evidence documents",
        type=["pdf", "jpg", "jpeg", "png"],
        accept_multiple_files=True,
    )
    decision = st.selectbox("Decision", ["approved", "rejected"])
    note = st.text_input("Decision note (required)")

    if st.button("Record review"):
        known_ids = {item.id for item in list_deliveries(connection)}
        exception_id = f"EX-{delivery_id}"
        if delivery_id not in known_ids:
            st.error("Unknown delivery ID.")
        elif not uploads:
            st.error("Upload at least one evidence document.")
        else:
            try:
                files = [
                    store_evidence(
                        settings.evidence_path, exception_id, upload.name, upload.getvalue()
                    )
                    for upload in uploads
                ]
                record = ExceptionRecord(
                    id=exception_id,
                    delivery_id=delivery_id,
                    reason=reason.strip(),
                    evidence=[notes.strip()] if notes.strip() else [],
                    evidence_files=files,
                )
                validate_exception_evidence(record)
                updated = decide_exception(record, ReviewState(decision), note)
            except ValueError as error:
                st.error(str(error))
            else:
                save_exception(connection, updated)
                save_event(
                    connection,
                    build_event(
                        delivery_id,
                        "exception_decided",
                        decision=updated.review_state.value,
                        note=updated.reviewer_note or "",
                    ),
                )
                st.success(f"Recorded {updated.review_state.value} decision for {delivery_id}.")

    saved = list_exceptions(connection)
    if saved:
        st.divider()
        st.subheader("Recorded reviews")
        st.dataframe(
            [
                {
                    "Exception": item.id,
                    "Delivery": item.delivery_id,
                    "Decision": item.review_state.value,
                    "Documents": len(item.evidence_files),
                    "Note": item.reviewer_note or "",
                }
                for item in saved
            ],
            use_container_width=True,
        )
