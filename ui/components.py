"""Reusable Streamlit presentation components."""

import streamlit as st


def status_badge(status: str) -> None:
    st.markdown(f"`{status.replace('_', ' ').title()}`")


def metric_card(label: str, value: str, help_text: str | None = None) -> None:
    st.metric(label, value, help=help_text)


def timeline(items: list[tuple[str, str]]) -> None:
    for timestamp, description in items:
        st.markdown(f"**{timestamp}** — {description}")
