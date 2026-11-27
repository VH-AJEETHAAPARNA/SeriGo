"""Load local stylesheet and motion enhancement."""

from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

_STATIC = Path(__file__).parent / "static"


def inject_motion() -> None:
    css = (_STATIC / "styles.css").read_text(encoding="utf-8")
    motion = (_STATIC / "motion.js").read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
    components.html(f"<script>{motion}</script>", height=0)
