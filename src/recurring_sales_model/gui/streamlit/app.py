# src/gui/streamlit/app.py

from pathlib import Path

import streamlit as st

FAVICON_PATH = Path(__file__).resolve().parent / "static" / "favicon.ico"

from src.recurring_sales_model.gui.streamlit.main_screen.main_page_renderer import (
    render_main_page
)


def run_app():
    st.set_page_config(
        page_title="Recurring Sales Financial Model",
        layout="wide",
        page_icon=str(FAVICON_PATH) if FAVICON_PATH.is_file() else None,
    )

    st.title(":material/monitoring: Recurring Sales Model")

    render_main_page()
