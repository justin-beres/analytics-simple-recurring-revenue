## src/gui/streamlit/subsection_inputs.py

import streamlit as st

from src.recurring_sales_model.application.use_cases.models import (
    ModelInputs
)
from src.recurring_sales_model.gui.streamlit.utils_format import (
    ICON_INPUTS,
    ICON_TIME_CONFIG,
    COL_GAP_SIZE,
    ICON_MONTHLY_INPUTS,
    ICON_SGA,
    format_expander,
    format_slider,
    render_styled_slider,
)
from src.recurring_sales_model.gui.streamlit.main_screen.subsection_inputs_sga import (
    render_sga_inputs,
)


def render_inputs() -> ModelInputs:
    # Apply consistent formatting to all sliders
    format_slider(
        track_height=18,
        thumb_size=28,
        track_color="#f0f0f0",
        thumb_color="#ffffff",
    )

    st.markdown(f"## {ICON_INPUTS} Inputs")

    # --- TIME CONFIG

    with st.container(
            border=True
    ):
        st.markdown(f"#### {ICON_TIME_CONFIG} Time Configuration")

        col1, col2, col3 = st.columns(3, gap=COL_GAP_SIZE)
        with col1:
            model_period = render_styled_slider(
                label="Model Period (months)",
                key="model_period",
                min_value=12,
                max_value=60,
                default_value=36,
                step=12,
            )

        with col2:
            sales_start_month = render_styled_slider(
                label="Sales Start Month",
                key="sales_start_month",
                min_value=1,
                max_value=model_period,
                default_value=2,
                step=1,
            )

    # --- OPERATING CONFIG

    st.write("")

    with st.container(
            border=True
    ):
        st.markdown(f"#### {ICON_MONTHLY_INPUTS} Commercial Assumptions")

        col11, col12, col13 = st.columns(3, gap=COL_GAP_SIZE)

        with col11:
            monthly_new_units = render_styled_slider(
                label="New Units per Month",
                key="monthly_new_units",
                min_value=0,
                max_value=2000,
                default_value=200,
                step=10,
            )

        with col12:
            sales_price = render_styled_slider(
                label="Sales Price per Unit",
                key="sales_price",
                min_value=0,
                max_value=200,
                default_value=40,
                step=1,
                value_format="${:,.0f}",
            )

        with col13:
            cogs_per_unit = render_styled_slider(
                label="COGS per Unit",
                key="cogs_per_unit",
                min_value=0,
                max_value=200,
                default_value=16,
                step=1,
                value_format="${:,.0f}",
            )

    # ---  MONTHLY SG&A

    st.write("")

    with st.container(
            border=True
    ):
        st.markdown(
            f"#### {ICON_SGA} Operating Expenses"
        )

        format_expander()
        with st.expander(
                "Monthly SG&A Profile",
                expanded=False,
        ):
            sga_periods = render_sga_inputs(
                model_period
            )

    # --- BUILD MODEL INPUTS

    return ModelInputs(
        model_period_months=model_period,
        sales_start_month=sales_start_month,
        monthly_new_units=monthly_new_units,
        sales_price_per_unit=sales_price,
        cogs_per_unit=cogs_per_unit,
        sga_periods=sga_periods,
    )
