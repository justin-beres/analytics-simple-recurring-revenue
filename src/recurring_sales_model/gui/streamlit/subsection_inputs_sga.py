# src/gui/streamlit/subsection_inputs_sga.py

import altair as alt
import pandas as pd
import streamlit as st

from src.recurring_sales_model.application.use_cases.models import (
    SgaPeriod,
)
from src.recurring_sales_model.gui.streamlit.utils_format import (
    COL_GAP_SIZE,
    render_styled_slider,
)
from src.recurring_sales_model.gui.streamlit.utils_chart import (
    format_chart
)

SGA_PERIOD_MONTHS = 6

DEFAULT_MONTHLY_SGA = 65_000
SGA_PERIOD_INCREMENT = 20_000
MAX_MONTHLY_SGA = 250_000
SGA_STEP = 5_000


def _render_sga_profile(
        sga_periods: tuple[SgaPeriod, ...],
) -> None:
    if not sga_periods:
        return

    rows = [
        {
            "month": period.start_month - 1,
            "sga": period.monthly_sga,
        }
        for period in sga_periods
    ]

    # Extend the final step through the forecast end.
    rows.append({
        "month": sga_periods[-1].end_month,
        "sga": sga_periods[-1].monthly_sga,
    })

    df = pd.DataFrame(rows)

    chart = (
        alt.Chart(df)
        .mark_line(
            interpolate="step-after",
            color="#C53948",
            strokeWidth=2.5,
        )
        .encode(
            x=alt.X(
                "month:Q",
                title="Elapsed Months",
                axis=alt.Axis(
                    format="d",
                    tickMinStep=1,
                ),
            ),
            y=alt.Y(
                "sga:Q",
                title="Monthly SG&A ($)",
                axis=alt.Axis(
                    format="$,.0f",
                ),
                scale=alt.Scale(zero=True),
            ),
            tooltip=[
                alt.Tooltip(
                    "month:Q",
                    title="Elapsed Months",
                ),
                alt.Tooltip(
                    "sga:Q",
                    title="Monthly SG&A",
                    format="$,.0f",
                ),
            ],
        )
    )

    chart = format_chart(
        chart,
        height=300,
    )

    st.altair_chart(
        chart,
        width="stretch",
    )


def render_sga_inputs(
        model_period_months: int,
) -> tuple[SgaPeriod, ...]:
    # st.markdown("#### :material/payments: Operating Expenses")

    periods: list[SgaPeriod] = []

    start_months = list(
        range(
            1,
            model_period_months + 1,
            SGA_PERIOD_MONTHS,
        )
    )

    col_sliders, col_chart = st.columns(2)

    with col_sliders:

        columns_per_row = 2

        for row_start in range(
                0,
                len(start_months),
                columns_per_row,
        ):

            columns = st.columns(
                columns_per_row,
                gap=COL_GAP_SIZE,
            )

            row_months = start_months[
                         row_start:row_start + columns_per_row
                         ]

            for column, start_month in zip(
                    columns,
                    row_months,
            ):
                end_month = min(
                    start_month + SGA_PERIOD_MONTHS - 1,
                    model_period_months,
                )

                # --- CALCULATE DEFAULT SG&A

                period_index = (
                        (start_month - 1)
                        // SGA_PERIOD_MONTHS
                )

                default_monthly_sga = min(
                    DEFAULT_MONTHLY_SGA
                    + period_index * SGA_PERIOD_INCREMENT,
                    MAX_MONTHLY_SGA,
                )

                # --- RENDER SLIDER

                with column:
                    monthly_sga = render_styled_slider(
                        label=f"Months {start_month}–{end_month}",
                        key=f"sga_period_{start_month}",
                        min_value=0,
                        max_value=MAX_MONTHLY_SGA,
                        default_value=default_monthly_sga,
                        step=SGA_STEP,
                        value_format="${:,.0f}",
                    )

                # --- CAPTURE PERIOD DATA

                periods.append(
                    SgaPeriod(
                        start_month=start_month,
                        end_month=end_month,
                        monthly_sga=monthly_sga,
                    )
                )

    sga_periods = tuple(periods)

    with col_chart:
        _render_sga_profile(sga_periods)

    return sga_periods
