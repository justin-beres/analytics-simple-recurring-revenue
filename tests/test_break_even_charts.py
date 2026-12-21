import pandas as pd

from src.recurring_sales_model.application.use_cases.models import (
    ModelInputs,
    MonthlyBreakEvenResult,
    SgaPeriod,
)
from src.recurring_sales_model.gui.streamlit.main_screen import (
    subsection_out_charts,
)


def _chart_inputs(
        model_period_months: int,
        gross_profit_per_unit: float = 10.0,
) -> ModelInputs:
    return ModelInputs(
        model_period_months=model_period_months,
        sales_start_month=1,
        monthly_new_units=1,
        sales_price_per_unit=gross_profit_per_unit,
        cogs_per_unit=0,
        sga_periods=(SgaPeriod(1, model_period_months, 100),),
    )


def _rendered_chart(monkeypatch, render_call):
    captured = []
    monkeypatch.setattr(
        subsection_out_charts.st,
        "altair_chart",
        lambda chart, **kwargs: captured.append(chart),
    )
    monkeypatch.setattr(
        subsection_out_charts.st,
        "markdown",
        lambda *args, **kwargs: None,
    )
    monkeypatch.setattr(
        subsection_out_charts.st,
        "caption",
        lambda *args, **kwargs: None,
    )

    render_call()
    assert len(captured) == 1
    return captured[0].to_dict()


def _primary_dataset(spec):
    name = spec["data"]["name"]
    return spec["datasets"][name]


def test_forecast_break_even_chart_retains_both_full_horizon_series(monkeypatch):
    inputs = _chart_inputs(4)
    monthly_results = (
        MonthlyBreakEvenResult(1, 0, 10, 10, -10),
        MonthlyBreakEvenResult(2, 10, 10, 10, 0),
        MonthlyBreakEvenResult(3, 20, 20, None, 0),
        MonthlyBreakEvenResult(4, 30, 30, 15, 15),
    )
    spec = _rendered_chart(
        monkeypatch,
        lambda: subsection_out_charts._render_monthly_break_even_chart(
            inputs,
            monthly_results,
            first_break_even_month=2,
            sustained_break_even_month=4,
        ),
    )

    records = _primary_dataset(spec)
    forecast = [
        row for row in records
        if row["series"] == "Forecast Active Units"
    ]
    requirement = [
        row for row in records
        if row["series"] == "Required Break-even Units"
    ]
    assert len(records) == 8
    assert [row["month"] for row in forecast] == [1, 2, 3, 4]
    assert [row["units"] for row in forecast] == [0, 10, 20, 30]
    assert [row["month"] for row in requirement] == [1, 2, 3, 4]
    assert [row["units"] for row in requirement] == [10, 10, None, 15]

    line_layers = [
        layer for layer in spec["layer"]
        if layer.get("mark", {}).get("type") == "line"
    ]
    assert len(line_layers) == 2
    assert all(layer.get("data") is None for layer in line_layers)
    assert [
        layer["transform"][0]["filter"] for layer in line_layers
    ] == [
        "(datum.series === 'Forecast Active Units')",
        "(datum.series === 'Required Break-even Units')",
    ]
    assert line_layers[0]["encoding"]["y"]["field"] == "units"
    assert line_layers[1]["mark"]["interpolate"] == "step-after"
    assert (
        line_layers[1]["mark"]["invalid"]
        == "break-paths-filter-domains"
    )
    assert line_layers[0]["encoding"]["x"]["scale"]["domain"] == [1, 4]
    assert line_layers[1]["encoding"]["x"]["scale"]["domain"] == [1, 4]
    assert line_layers[0]["encoding"]["y"]["scale"]["domain"] == [0, 30]
    assert len(spec["layer"]) == 4


def test_forecast_break_even_chart_preserves_primary_data_without_annotations(
    monkeypatch,
):
    inputs = _chart_inputs(3)
    monthly_results = (
        MonthlyBreakEvenResult(1, 0, 10, 10, -10),
        MonthlyBreakEvenResult(2, 10, 10, None, 0),
        MonthlyBreakEvenResult(3, 20, 10, None, 10),
    )
    spec = _rendered_chart(
        monkeypatch,
        lambda: subsection_out_charts._render_monthly_break_even_chart(
            inputs,
            monthly_results,
            first_break_even_month=None,
            sustained_break_even_month=None,
        ),
    )

    assert len(spec["layer"]) == 2
    records = _primary_dataset(spec)
    assert len(records) == 6
    requirements = [
        row["units"]
        for row in records
        if row["series"] == "Required Break-even Units"
    ]
    assert requirements == [10, None, None]
    assert spec["layer"][0]["encoding"]["x"]["scale"]["domain"] == [1, 3]


def test_forecast_break_even_chart_handles_decreasing_requirement_and_one_event(
    monkeypatch,
):
    inputs = _chart_inputs(6)
    thresholds = (20, 20, 15, 15, 10, 10)
    monthly_results = tuple(
        MonthlyBreakEvenResult(
            month=month,
            active_units=month * 5,
            monthly_sga=threshold * 10,
            break_even_units=threshold,
            ebitda=month,
        )
        for month, threshold in enumerate(thresholds, start=1)
    )
    spec = _rendered_chart(
        monkeypatch,
        lambda: subsection_out_charts._render_monthly_break_even_chart(
            inputs,
            monthly_results,
            first_break_even_month=1,
            sustained_break_even_month=None,
        ),
    )

    records = _primary_dataset(spec)
    assert len(records) == 12
    assert [
        row["units"] for row in records
        if row["series"] == "Required Break-even Units"
    ] == list(thresholds)
    assert len(spec["layer"]) == 4
    annotation_rows = [
        rows for rows in spec["datasets"].values()
        if rows and isinstance(rows[0], dict) and "event" in rows[0]
    ]
    assert len(annotation_rows) == 1
    assert len(annotation_rows[0]) == 1


def test_monthly_profit_annotations_use_actual_ebitda_and_keep_zero_line(
    monkeypatch,
):
    monthly_df = pd.DataFrame({
        "month": [1, 2, 3],
        "gross_profit": [0, 20, 30],
        "sga": [10, 10, 10],
        "ebitda": [-10, 10, 20],
    })
    spec = _rendered_chart(
        monkeypatch,
        lambda: subsection_out_charts._render_monthly_profit_chart(
            monthly_df,
            first_break_even_month=2,
            sustained_break_even_month=2,
        ),
    )

    assert spec["layer"][0]["encoding"]["x"]["scale"]["domain"] == [1, 3]
    assert any(
        layer.get("mark", {}).get("type") == "rule"
        for layer in spec["layer"]
    )
    annotation_sets = [
        rows for rows in spec["datasets"].values()
        if rows and isinstance(rows[0], dict) and "label" in rows[0]
    ]
    assert len(annotation_sets) == 1
    assert annotation_sets[0][0]["month"] == 2
    assert annotation_sets[0][0]["ebitda"] == 10
    assert "Month 2 ($10)" in annotation_sets[0][0]["label"]
