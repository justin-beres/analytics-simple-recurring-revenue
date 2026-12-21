# src/gui/streamlit/app.py

from pathlib import Path
from PIL import Image

import streamlit as st

FAVICON_PATH = Path(
    r"C:\Users\jbere\Documents\Python\admin\finance_and_accounting"
    r"\economic_models\commercial_models\recurring_revenue_model"
    r"\simple\src\recurring_sales_model\gui\streamlit\static"
    r"\favicon.ico"
)

from src.recurring_sales_model.gui.streamlit.main_screen.main_page_renderer import (
    render_main_page
)


def run_app():
    st.set_page_config(
        page_title="Recurring Sales Financial Model",
        layout="wide",
        # page_icon=FAVICON_PATH
        page_icon=Image.open(FAVICON_PATH),
    )

    st.title(":material/monitoring: Recurring Sales Model")

    render_main_page()
