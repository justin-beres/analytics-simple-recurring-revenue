# src/gui/streamlit/main_page_renderer.py

from dataclasses import asdict

import pandas as pd
import streamlit as st

from src.recurring_sales_model.application.use_cases.models import (
    ModelInputs,
    MonthlyResult,
    AnnualResult,
    BreakEvenResult,
    MonthlyBreakEvenResult,
)
from src.recurring_sales_model.application.use_cases.calculations import (
    calculate_monthly_results,
    calculate_annual_results,
    calculate_break_even_units,
    calculate_break_even_sales,
    calculate_break_even_month,
    calculate_sustained_break_even_month,
    calculate_monthly_break_even_results,
)
from src.recurring_sales_model.gui.streamlit.main_screen.call_use_cases import (
    build_income_statement_dataframe,
    calculate_break_even_analysis,
)
from src.recurring_sales_model.gui.streamlit.main_screen.subsection_inputs import (
    render_inputs
)
from src.recurring_sales_model.gui.streamlit.main_screen.subsection_out_charts import (
    render_financial_charts
)
from src.recurring_sales_model.gui.streamlit.main_screen.subsection_out_metric_cards import (
    render_metrics
)
from src.recurring_sales_model.gui.streamlit.utils_format import (
    COL_GAP_SIZE,
    ICON_RESULTS,
    ICON_ANNUAL_PL,
    ICON_DETAILED_TABLES,
)


def _render_monthly_detail(
        monthly_df: pd.DataFrame,
) -> None:
    st.write("")

    st.markdown(
        f"##### {ICON_DETAILED_TABLES} Monthly Detail"
    )

    with st.container(border=True):
        with st.expander("Detail Table"):
            st.dataframe(
                monthly_df.style.format({
                    "sales": "${:,.0f}",
                    "cogs": "${:,.0f}",
                    "gross_profit": "${:,.0f}",
                    "sga": "${:,.0f}",
                    "ebitda": "${:,.0f}",
                    "new_units": "{:,}",
                    "active_units": "{:,}",
                }),
                hide_index=True,
                width="stretch",
            )


def _render_income_statement(
        annual_results: tuple[AnnualResult, ...],
) -> None:
    income_statement = build_income_statement_dataframe(
        annual_results
    )

    st.write("")

    col1, _ = st.columns(
        2,
        gap=COL_GAP_SIZE,
    )

    with col1:
        st.markdown(
            f"#### {ICON_ANNUAL_PL} Annual Income Statement"
        )

        st.dataframe(
            income_statement.style.format("${:,.0f}"),
            width="stretch",
        )


def _render_outputs(
        inputs: ModelInputs,
        monthly_results: tuple[MonthlyResult, ...],
        annual_results: tuple[AnnualResult, ...],
        break_even_results: tuple[BreakEvenResult, ...],
        monthly_break_even_results: tuple[MonthlyBreakEvenResult, ...],
        reference_month: int,
        reference_break_even_units: int | None,
        reference_break_even_sales: float | None,
        first_break_even_month: int | None,
        sustained_break_even_month: int | None,
) -> None:
    st.divider()
    st.markdown(f"## {ICON_RESULTS} Results")
    st.write("")

    # --- PREPARE VIEW DATA

    monthly_df = pd.DataFrame(
        [asdict(result) for result in monthly_results]
    )

    # --- METRICS

    render_metrics(
        inputs=inputs,
        monthly_results=monthly_results,
        reference_month=reference_month,
        reference_break_even_units=reference_break_even_units,
        reference_break_even_sales=reference_break_even_sales,
        first_break_even_month=first_break_even_month,
        sustained_break_even_month=sustained_break_even_month,
    )

    # --- ANNUAL INCOME STATEMENT

    _render_income_statement(
        annual_results
    )

    # --- FINANCIAL CHARTS

    st.write("")
    st.markdown(
        "#### :material/monitoring: Financial Performance"
    )

    render_financial_charts(
        inputs=inputs,
        monthly_df=monthly_df,
        break_even_results=break_even_results,
        monthly_break_even_results=monthly_break_even_results,
        reference_month=reference_month,
        reference_break_even_units=reference_break_even_units,
        first_break_even_month=first_break_even_month,
        sustained_break_even_month=sustained_break_even_month,
    )

    # --- MONTHLY DETAIL

    _render_monthly_detail(
        monthly_df
    )


def render_main_page() -> None:
    # --- CAPTURE MODEL INPUTS

    inputs: ModelInputs = render_inputs()

    # --- EXECUTE MODEL

    monthly_results: tuple[MonthlyResult, ...] = (
        calculate_monthly_results(
            inputs=inputs,
        )
    )

    annual_results: tuple[AnnualResult, ...] = (
        calculate_annual_results(
            monthly_results=monthly_results,
        )
    )

    # --- BREAK-EVEN ANALYSIS

    reference_month = inputs.model_period_months

    reference_break_even_units = calculate_break_even_units(
        inputs=inputs,
        month=reference_month,
    )
    reference_break_even_sales = calculate_break_even_sales(
        inputs=inputs,
        month=reference_month,
    )
    first_break_even_month = calculate_break_even_month(
        monthly_results
    )
    sustained_break_even_month = (
        calculate_sustained_break_even_month(monthly_results)
    )
    monthly_break_even_results = calculate_monthly_break_even_results(
        inputs=inputs,
        monthly_results=monthly_results,
    )

    break_even_results: tuple[BreakEvenResult, ...] = (
        calculate_break_even_analysis(
            inputs=inputs,
            monthly_results=monthly_results,
            reference_month=reference_month,
            reference_break_even_units=reference_break_even_units,
        )
    )

    # --- RENDER RESULTS

    _render_outputs(
        inputs=inputs,
        monthly_results=monthly_results,
        annual_results=annual_results,
        break_even_results=break_even_results,
        monthly_break_even_results=monthly_break_even_results,
        reference_month=reference_month,
        reference_break_even_units=reference_break_even_units,
        reference_break_even_sales=reference_break_even_sales,
        first_break_even_month=first_break_even_month,
        sustained_break_even_month=sustained_break_even_month,
    )
