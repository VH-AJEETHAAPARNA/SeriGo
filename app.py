"""Streamlit entry point for the SeriGo demo."""

import streamlit as st

from config import settings
from data.generator import generate_deliveries, generate_riders
from storage.db import connect, initialize
from storage.repositories import list_deliveries, save_delivery
from ui.animations import inject_motion
from ui.customer_tab import render as render_customer
from ui.dispatch_tab import render as render_dispatch
from ui.review_tab import render as render_review

st.set_page_config(page_title="SeriGo | Delivery operations", page_icon="🚚", layout="wide")
inject_motion()
st.title("SeriGo")
st.caption("Delivery operations, made more predictable.")

connection = connect(settings.database_path)
initialize(connection)
if not list_deliveries(connection):
    for delivery in generate_deliveries(seed=settings.random_seed):
        save_delivery(connection, delivery)
riders = generate_riders()

customer_tab, dispatch_tab, review_tab = st.tabs(["Customer", "Dispatch", "Exception review"])
with customer_tab:
    render_customer(connection)
with dispatch_tab:
    render_dispatch(connection, riders)
with review_tab:
    render_review(connection)
