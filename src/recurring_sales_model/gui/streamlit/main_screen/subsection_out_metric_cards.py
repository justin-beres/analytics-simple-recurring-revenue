import streamlit as st

from src.recurring_sales_model.application.use_cases.models import (
    ModelInputs,
    MonthlyResult,
)
from src.recurring_sales_model.gui.streamlit.utils_format import (
    COL_GAP_SIZE,
)


def render_metrics(
        inputs: ModelInputs,
        monthly_results: tuple[MonthlyResult, ...],
        reference_month: int,
        reference_break_even_units: int | None,
        reference_break_even_sales: float | None,
        first_break_even_month: int | None,
        sustained_break_even_month: int | None,
) -> None:
    margin = inputs.gross_profit_margin
    ending_result = monthly_results[-1]
    reference_sga = monthly_results[reference_month - 1].sga

    st.markdown("#### Commercial Performance")
    col11, col12, col13 = st.columns(3, gap=COL_GAP_SIZE)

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
        f"{ending_result.active_units:,}",
        border=True,
    )

    st.markdown(
        "#### Break-even Volume at Ending Operating Expenses"
    )
    st.caption(
        "Required monthly sales and active units to cover the operating "
        f"expense level at the end of the forecast (Month {reference_month})."
    )

    col21, col22, col23 = st.columns(3, gap=COL_GAP_SIZE)
    col21.metric(
        "Ending Monthly SG&A",
        f"${reference_sga:,.0f}",
        help=(
            f"Monthly SG&A applicable to model month {reference_month}."
        ),
        border=True,
    )
    col22.metric(
        "Required Active Units",
        (
            f"{reference_break_even_units:,}"
            if reference_break_even_units is not None
            else "Not achievable"
        ),
        help=(
            "A finite unit threshold requires positive gross profit "
            "per unit when SG&A is positive."
        ),
        border=True,
    )
    col23.metric(
        "Required Monthly Sales",
        (
            f"${reference_break_even_sales:,.0f}"
            if reference_break_even_sales is not None
            else "Not achievable"
        ),
        border=True,
    )

    if (
            reference_break_even_units == 0
            and reference_sga == 0
            and inputs.gross_profit_per_unit <= 0
    ):
        col22.caption(
            "Zero units meet nonnegative EBITDA at zero SG&A; "
            "negative unit gross profit makes added units loss-making."
        )

    st.markdown("#### Time-Based Break-even")
    col31, col32, col33 = st.columns(3, gap=COL_GAP_SIZE)

    first_active_units = (
        monthly_results[first_break_even_month - 1].active_units
        if first_break_even_month is not None
        else None
    )

    sustained_active_units = (
        monthly_results[sustained_break_even_month - 1].active_units
        if sustained_break_even_month is not None
        else None
    )

    col31.metric(
        label="First EBITDA Break-even",
        value=(
            f"Month {first_break_even_month}"
            if first_break_even_month is not None
            else "Not reached"
        ),
        delta=(
            f"{first_active_units:,} active units"
            if first_active_units is not None
            else None
        ),
        delta_color="off",
        delta_arrow="off",
        help=(
            "The earliest model month with nonnegative monthly EBITDA."
        ),
        border=True,
    )

    col32.metric(
        label="Sustained EBITDA Break-even",
        value=(
            f"Month {sustained_break_even_month}"
            if sustained_break_even_month is not None
            else "Not reached"
        ),
        delta=(
            f"{sustained_active_units:,} active units"
            if sustained_active_units is not None
            else None
        ),
        delta_color="off",
        delta_arrow="off",
        help=(
            "The earliest month from which every remaining modeled month "
            "has nonnegative EBITDA. This applies only through the "
            "forecast horizon."
        ),
        border=True,
    )

    col33.metric(
        label="Ending Monthly EBITDA",
        value=f"${ending_result.ebitda:,.0f}",
        delta=f"Model month {ending_result.month}",
        delta_color="off",
        delta_arrow="off",
        border=True,
    )
