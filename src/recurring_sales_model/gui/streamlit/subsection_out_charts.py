# src/gui/streamlit/subsection_out_charts.py

from dataclasses import asdict

import altair as alt
import pandas as pd
import streamlit as st

from src.recurring_sales_model.application.use_cases.calculations import (
    calculate_break_even_units
)
from src.recurring_sales_model.application.use_cases.models import (
    ModelInputs,
    BreakEvenResult
)
from src.recurring_sales_model.gui.streamlit.utils_chart import (
    format_chart,
)
from src.recurring_sales_model.gui.streamlit.utils_format import (
    COL_GAP_SIZE
)


def _render_monthly_profit_chart(
        monthly_df: pd.DataFrame,
) -> None:
    # --- PREPARE CHART DATA

    chart_df = monthly_df.melt(
        id_vars=["month"],
        value_vars=[
            "gross_profit",
            "sga",
            "ebitda",
        ],
        var_name="metric",
        value_name="amount",
    )

    # --- FORMAT METRIC LABELS

    chart_df["metric"] = chart_df["metric"].replace({
        "gross_profit": "Gross Profit",
        "sga": "SG&A",
        "ebitda": "EBITDA",
    })

    # --- BUILD CHART

    st.markdown("##### Monthly Profit")

    chart = (
        alt.Chart(chart_df)
        .mark_line(strokeWidth=2.5)
        .encode(
            x=alt.X(
                "month:Q",
                title="Month",
                axis=alt.Axis(format="d"),
            ),
            y=alt.Y(
                "amount:Q",
                title="Monthly Amount ($)",
                axis=alt.Axis(format="$,.0f"),
            ),
            color=alt.Color(
                "metric:N",
                title=None,
                scale=alt.Scale(
                    domain=[
                        "EBITDA",
                        "Gross Profit",
                        "SG&A",
                    ],
                    range=[
                        "#2563EB",
                        "#87CEFA",
                        "#C53948",
                    ],
                ),
                legend=alt.Legend(
                    orient="bottom",
                ),
            ),
            tooltip=[
                alt.Tooltip(
                    "month:Q",
                    title="Month",
                    format="d",
                ),
                alt.Tooltip(
                    "metric:N",
                    title="Metric",
                ),
                alt.Tooltip(
                    "amount:Q",
                    title="Amount",
                    format="$,.0f",
                ),
            ],
        )
    )

    # --- FORMAT CHART

    chart = format_chart(
        chart,
        height=360,
    )

    # --- RENDER CHART

    st.altair_chart(
        chart,
        width="stretch",
    )


def _render_break_even_chart(
        inputs: ModelInputs,
        break_even_results: tuple[BreakEvenResult, ...],
        reference_month: int,
) -> None:
    st.markdown(
        f"##### EBITDA Break-even Analysis - Month {reference_month}"
    )

    df = pd.DataFrame(
        [asdict(result) for result in break_even_results]
    )

    break_even_units = calculate_break_even_units(
        inputs=inputs,
        month=reference_month,
    )

    # --- EBITDA LINE

    ebitda_line = (
        alt.Chart(df)
        .mark_line(
            color="#2563EB",
            strokeWidth=2.5,
        )
        .encode(
            x=alt.X(
                "active_units:Q",
                title="Active Units",
                axis=alt.Axis(format=",d"),
            ),
            y=alt.Y(
                "ebitda:Q",
                title="Monthly EBITDA ($)",
                axis=alt.Axis(format="$,.0f"),
            ),
            tooltip=[
                alt.Tooltip(
                    "active_units:Q",
                    title="Active Units",
                    format=",d",
                ),
                alt.Tooltip(
                    "ebitda:Q",
                    title="Monthly EBITDA",
                    format="$,.0f",
                ),
            ],
        )
    )

    # --- HORIZONTAL ZERO LINE

    zero_line = (
        alt.Chart(
            pd.DataFrame({"ebitda": [0]})
        )
        .mark_rule(
            color="#888888",
            strokeDash=[5, 5],
            strokeWidth=1.2,
        )
        .encode(
            y="ebitda:Q",
        )
    )

    chart = ebitda_line + zero_line

    # --- BREAK-EVEN ANNOTATIONS

    break_even_result = next(
        (
            result
            for result in break_even_results
            if result.active_units == break_even_units
        ),
        None,
    )

    if break_even_result is not None:
        annotation_df = pd.DataFrame({
            "active_units": [
                break_even_result.active_units
            ],
            "ebitda": [
                break_even_result.ebitda
            ],
            "y_min": [
                min(0, df["ebitda"].min())
            ],
            "label": [
                f"{break_even_result.active_units:,} units"
            ],
        })

        # Vertical dashed line

        vertical_line = (
            alt.Chart(annotation_df)
            .mark_rule(
                color="#C53948",
                strokeDash=[5, 5],
                strokeWidth=1.5,
            )
            .encode(
                x="active_units:Q",
                y="y_min:Q",
                y2="ebitda:Q",
            )
        )

        # Break-even marker

        marker = (
            alt.Chart(annotation_df)
            .mark_circle(
                color="#C53948",
                size=90,
                opacity=1,
            )
            .encode(
                x="active_units:Q",
                y="ebitda:Q",
            )
        )

        # Break-even text label

        text = (
            alt.Chart(annotation_df)
            .mark_text(
                align="left",
                baseline="bottom",
                dx=8,
                dy=-8,
                fontSize=12,
                fontWeight="bold",
            )
            .encode(
                x="active_units:Q",
                y="ebitda:Q",
                text="label:N",
            )
        )

        chart = (
                chart
                + vertical_line
                + marker
                + text
        )

    # --- FORMAT CHART

    chart = format_chart(
        chart,
    )

    # --- RENDER CHART

    st.altair_chart(
        chart,
        width="stretch",
    )


def render_financial_charts(
        inputs: ModelInputs,
        monthly_df: pd.DataFrame,
        break_even_results: tuple[BreakEvenResult, ...],
        reference_month: int,
) -> None:
    with st.container(border=True):
        col_profit, col_break_even = st.columns(
            [1, 1],
            gap=COL_GAP_SIZE,
        )

        with col_profit:
            _render_monthly_profit_chart(
                monthly_df=monthly_df,
            )

        with col_break_even:
            _render_break_even_chart(
                inputs=inputs,
                break_even_results=break_even_results,
                reference_month=reference_month,
            )
