# src/gui/streamlit/subsection_out_charts.py

from dataclasses import asdict

import altair as alt
import pandas as pd
import streamlit as st

from src.recurring_sales_model.application.use_cases.models import (
    ModelInputs,
    BreakEvenResult,
    MonthlyBreakEvenResult,
)
from src.recurring_sales_model.gui.streamlit.utils_chart import (
    format_chart,
)
from src.recurring_sales_model.gui.streamlit.utils_format import (
    COL_GAP_SIZE
)


def _render_monthly_profit_chart(
        monthly_df: pd.DataFrame,
        first_break_even_month: int | None,
        sustained_break_even_month: int | None,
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

    st.markdown("##### Monthly Profit Forecast")

    month_min = int(monthly_df["month"].min())
    month_max = int(monthly_df["month"].max())

    chart = (
        alt.Chart(chart_df)
        .mark_line(strokeWidth=2.5)
        .encode(
            x=alt.X(
                "month:Q",
                title="Model Month",
                scale=alt.Scale(
                    domain=[month_min, month_max],
                    nice=False,
                ),
                axis=alt.Axis(format="d", tickMinStep=1),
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

    zero_ebitda_line = (
        alt.Chart(pd.DataFrame({"amount": [0]}))
        .mark_rule(
            color="#777777",
            strokeDash=[5, 5],
            strokeWidth=1.2,
        )
        .encode(y="amount:Q")
    )

    events: list[dict[str, object]] = []
    if (
            first_break_even_month is not None
            and first_break_even_month == sustained_break_even_month
    ):
        result = monthly_df.loc[
            monthly_df["month"] == first_break_even_month
        ].iloc[0]
        events.append({
            "month": int(result["month"]),
            "ebitda": float(result["ebitda"]),
            "event": "First and sustained EBITDA break-even",
            "label": (
                f"First & sustained: Month {int(result['month'])} "
                f"(${result['ebitda']:,.0f})"
            ),
        })
    else:
        for month, event, short_label in (
            (
                first_break_even_month,
                "First EBITDA break-even",
                "First",
            ),
            (
                sustained_break_even_month,
                "Sustained EBITDA break-even",
                "Sustained",
            ),
        ):
            if month is None:
                continue
            result = monthly_df.loc[
                monthly_df["month"] == month
            ].iloc[0]
            events.append({
                "month": int(result["month"]),
                "ebitda": float(result["ebitda"]),
                "event": event,
                "label": (
                    f"{short_label}: Month {int(result['month'])} "
                    f"(${result['ebitda']:,.0f})"
                ),
            })

    chart = chart + zero_ebitda_line
    if events:
        event_df = pd.DataFrame(events)
        markers = (
            alt.Chart(event_df)
            .mark_point(
                filled=True,
                color="#6B21A8",
                size=100,
            )
            .encode(
                x="month:Q",
                y="ebitda:Q",
                tooltip=[
                    alt.Tooltip("event:N", title="Break-even Event"),
                    alt.Tooltip("month:Q", title="Model Month", format="d"),
                    alt.Tooltip("ebitda:Q", title="Monthly EBITDA", format="$,.0f"),
                ],
            )
        )
        marker_labels = (
            alt.Chart(event_df)
            .mark_text(
                align="left",
                baseline="bottom",
                dx=7,
                dy=-8,
                fontSize=10,
                fontWeight="bold",
                color="#4B1D6B",
            )
            .encode(
                x="month:Q",
                y="ebitda:Q",
                text="label:N",
            )
        )
        chart = chart + markers + marker_labels

    # --- FORMAT CHART

    chart = format_chart(
        chart,
        height=350,
    )

    # --- RENDER CHART

    st.altair_chart(
        chart,
        width="stretch",
    )


def _render_break_even_chart(
        break_even_results: tuple[BreakEvenResult, ...],
        reference_month: int,
        reference_break_even_units: int | None,
) -> None:
    st.markdown(
        "##### EBITDA Sensitivity to Active Unit Volume"
    )

    df = pd.DataFrame(
        [asdict(result) for result in break_even_results]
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
            if result.active_units == reference_break_even_units
               and reference_break_even_units is not None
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
        height=350,
    )

    # --- RENDER CHART

    st.altair_chart(
        chart,
        width="stretch",
    )


def _render_monthly_break_even_chart(
        inputs: ModelInputs,
        monthly_break_even_results: tuple[MonthlyBreakEvenResult, ...],
        first_break_even_month: int | None,
        sustained_break_even_month: int | None,
) -> None:
    st.markdown("##### Forecast Units vs. Break-even")

    chart_rows: list[dict[str, object]] = []
    for result in monthly_break_even_results:
        shared_values = {
            "month": result.month,
            "active_units": result.active_units,
            "break_even_units": result.break_even_units,
            "monthly_sga": result.monthly_sga,
            "ebitda": result.ebitda,
            "unit_difference": (
                result.active_units - result.break_even_units
                if result.break_even_units is not None
                else None
            ),
        }
        chart_rows.extend((
            {
                **shared_values,
                "series": "Forecast Active Units",
                "units": result.active_units,
            },
            {
                **shared_values,
                "series": "Required Break-even Units",
                "units": result.break_even_units,
            },
        ))

    chart_data = pd.DataFrame(chart_rows)

    tooltip = [
        alt.Tooltip("month:Q", title="Model Month", format="d"),
        alt.Tooltip(
            "active_units:Q",
            title="Forecast Active Units",
            format=",d",
        ),
        alt.Tooltip(
            "break_even_units:Q",
            title="Required Break-even Units",
            format=",d",
        ),
        alt.Tooltip(
            "monthly_sga:Q",
            title="Monthly SG&A",
            format="$,.0f",
        ),
        alt.Tooltip(
            "ebitda:Q",
            title="Monthly EBITDA",
            format="$,.0f",
        ),
        alt.Tooltip(
            "unit_difference:Q",
            title="Units Above / (Below) Requirement",
            format="+,.0f",
        ),
    ]

    color = alt.Color(
        "series:N",
        title=None,
        scale=alt.Scale(
            domain=[
                "Forecast Active Units",
                "Required Break-even Units",
            ],
            range=["#2563EB", "#C53948"],
        ),
        legend=alt.Legend(orient="bottom"),
    )

    units_min = min(
        0,
        min(result.active_units for result in monthly_break_even_results),
        min(
            (
                result.break_even_units
                for result in monthly_break_even_results
                if result.break_even_units is not None
            ),
            default=0,
        ),
    )
    units_max = max(
        max(result.active_units for result in monthly_break_even_results),
        max(
            (
                result.break_even_units
                for result in monthly_break_even_results
                if result.break_even_units is not None
            ),
            default=0,
        ),
    )

    forecast_line = (
        alt.Chart(chart_data)
        .transform_filter(
            alt.datum.series == "Forecast Active Units"
        )
        .mark_line(strokeWidth=2.5)
        .encode(
            x=alt.X(
                "month:Q",
                title="Model Month",
                scale=alt.Scale(
                    domain=[1, inputs.model_period_months],
                    nice=False,
                ),
                axis=alt.Axis(format="d", tickMinStep=1),
            ),
            y=alt.Y(
                "units:Q",
                title="Active Units",
                scale=alt.Scale(domain=[units_min, units_max]),
                axis=alt.Axis(format=",d"),
            ),
            color=color,
            tooltip=tooltip,
        )
    )

    break_even_line = (
        alt.Chart(chart_data)
        .transform_filter(
            alt.datum.series == "Required Break-even Units"
        )
        .mark_line(
            interpolate="step-after",
            invalid="break-paths-filter-domains",
            strokeWidth=2.5,
        )
        .encode(
            x=alt.X(
                "month:Q",
                title="Model Month",
                scale=alt.Scale(
                    domain=[1, inputs.model_period_months],
                    nice=False,
                ),
                axis=alt.Axis(format="d", tickMinStep=1),
            ),
            y=alt.Y(
                "units:Q",
                title="Active Units",
                scale=alt.Scale(domain=[units_min, units_max]),
                axis=alt.Axis(format=",d"),
            ),
            color=color,
            tooltip=tooltip,
        )
    )

    events: list[dict[str, object]] = []
    if (
            first_break_even_month is not None
            and first_break_even_month == sustained_break_even_month
    ):
        result = monthly_break_even_results[
            first_break_even_month - 1
            ]
        events.append({
            "month": result.month,
            "active_units": result.active_units,
            "ebitda": result.ebitda,
            "event": "First and sustained EBITDA break-even",
            "label": "First & sustained break-even",
        })
    else:
        for month, event, label in (
                (
                        first_break_even_month,
                        "First EBITDA break-even",
                        "First break-even",
                ),
                (
                        sustained_break_even_month,
                        "Sustained EBITDA break-even",
                        "Sustained break-even",
                ),
        ):
            if month is None:
                continue
            result = monthly_break_even_results[month - 1]
            events.append({
                "month": result.month,
                "active_units": result.active_units,
                "ebitda": result.ebitda,
                "event": event,
                "label": label,
            })

    chart = forecast_line + break_even_line
    if events:
        event_df = pd.DataFrame(events)
        event_points = (
            alt.Chart(event_df)
            .mark_point(
                filled=True,
                color="#6B21A8",
                size=110,
            )
            .encode(
                x="month:Q",
                y="active_units:Q",
                tooltip=[
                    alt.Tooltip(
                        "event:N",
                        title="Break-even Event",
                    ),
                    alt.Tooltip(
                        "month:Q",
                        title="Model Month",
                        format="d",
                    ),
                    alt.Tooltip(
                        "active_units:Q",
                        title="Forecast Active Units",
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
        event_labels = (
            alt.Chart(event_df)
            .mark_text(
                align="left",
                baseline="bottom",
                dx=8,
                dy=-9,
                fontSize=11,
                fontWeight="bold",
                color="#4B1D6B",
            )
            .encode(
                x="month:Q",
                y="active_units:Q",
                text="label:N",
            )
        )
        chart = chart + event_points + event_labels

    chart = format_chart(chart, height=350)
    st.altair_chart(chart, width="stretch")


def render_financial_charts(
        inputs: ModelInputs,
        monthly_df: pd.DataFrame,
        break_even_results: tuple[BreakEvenResult, ...],
        monthly_break_even_results: tuple[MonthlyBreakEvenResult, ...],
        reference_month: int,
        reference_break_even_units: int | None,
        first_break_even_month: int | None,
        sustained_break_even_month: int | None,
) -> None:
    with st.container(border=True):
        col_profit, col_break_even, col1 = st.columns(
            [1, 1, 1],
            gap=COL_GAP_SIZE,
        )

        with col_profit:
            _render_monthly_profit_chart(
                monthly_df=monthly_df,
                first_break_even_month=first_break_even_month,
                sustained_break_even_month=sustained_break_even_month,
            )

        with col_break_even:
            _render_monthly_break_even_chart(
                inputs=inputs,
                monthly_break_even_results=monthly_break_even_results,
                first_break_even_month=first_break_even_month,
                sustained_break_even_month=sustained_break_even_month,
            )

        st.caption(
            "With positive gross profit per unit, break-even occurs when "
            "forecast active units meet or exceed the required volume. "
            "Sustained break-even indicates nonnegative monthly EBITDA through "
            "the end of the forecast."
        )
        if (
                inputs.gross_profit_per_unit <= 0
                and any(
                    result.monthly_sga == 0
                    for result in monthly_break_even_results
                )
        ):
            st.caption(
                "When SG&A is zero and gross profit per unit is nonpositive, "
                "the zero-unit threshold represents zero-volume feasibility; "
                "additional units can produce negative EBITDA."
            )

        reference_sga = float(
            monthly_df.loc[
                monthly_df["month"] == reference_month,
                "sga",
            ].iloc[0]
        )

        # col1, _ = st.columns(2, gap="large")
        with col1:
            # with st.expander(
            #        "Volume-Based Break-even Sensitivity Analysis",
            #        expanded=False,
            #):
            _render_break_even_chart(
                break_even_results=break_even_results,
                reference_month=reference_month,
                reference_break_even_units=reference_break_even_units,
            )
            st.caption(
                "Hypothetical monthly EBITDA at different active-unit volumes, "
                f"holding monthly SG&A constant at ${reference_sga:,.0f}, "
                f"based on Model Month {reference_month}."
            )
