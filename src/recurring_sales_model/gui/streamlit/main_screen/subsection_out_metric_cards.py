# src/gui/streamlit/subsection_out_metric_cards.py

import streamlit as st

from src.recurring_sales_model.application.use_cases.calculations import (
    calculate_break_even_units,
    calculate_break_even_sales,
    calculate_break_even_month
)
from src.recurring_sales_model.application.use_cases.models import (
    ModelInputs,
    MonthlyResult
)
from src.recurring_sales_model.gui.streamlit.utils_format import (
    COL_GAP_SIZE
)


def render_metrics(
        inputs: ModelInputs,
        monthly_results: tuple[MonthlyResult, ...],
        reference_month: int,
) -> None:
    # --- CALCULATE METRIC VALUES

    margin = inputs.gross_profit_margin

    break_even_units = calculate_break_even_units(
        inputs=inputs,
        month=reference_month,
    )

    break_even_sales = calculate_break_even_sales(
        inputs=inputs,
        month=reference_month,
    )

    break_even_month = calculate_break_even_month(
        monthly_results
    )

    # --- ROW 1: UNIT ECONOMICS

    col11, col12, col13 = st.columns(
        3,
        gap=COL_GAP_SIZE,
    )

    col11.metric(
        "Gross Profit per Unit",
        f"${inputs.gross_profit_per_unit:,.2f}",
        border=True,
    )

    col12.metric(
        "Gross Profit Margin",
        f"{margin:.1%}" if margin is not None else "N/A",
        border=True,
    )

    col13.metric(
        "Ending Active Units",
        f"{monthly_results[-1].active_units:,}",
        border=True,
    )

    # --- ROW 2: BREAK-EVEN METRICS

    col21, col22, col23 = st.columns(
        3,
        gap=COL_GAP_SIZE,
    )

    col21.metric(
        "Break-even Active Units",
        (
            f"{break_even_units:,}"
            if break_even_units is not None
            else "N/A"
        ),
        border=True,
    )

    col22.metric(
        "Break-even Monthly Sales",
        (
            f"${break_even_sales:,.0f}"
            if break_even_sales is not None
            else "N/A"
        ),
        border=True,
    )

    col23.metric(
        "EBITDA Break-even Month",
        (
            f"Month {break_even_month}"
            if break_even_month is not None
            else "Not reached"
        ),
        border=True,
    )
