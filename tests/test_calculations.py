import math

import pytest

from src.recurring_sales_model.application.use_cases.calculations import (
    calculate_annual_results,
    calculate_break_even_month,
    calculate_break_even_results,
    calculate_break_even_sales,
    calculate_break_even_units,
    calculate_cumulative_break_even_month,
    calculate_monthly_results,
    calculate_monthly_sga,
    calculate_sustained_break_even_month,
    validate_sga_periods,
)
from src.recurring_sales_model.application.use_cases.models import (
    ModelInputs,
    MonthlyResult,
    SgaPeriod,
)


def _inputs(
    *,
    model_period_months=3,
    sales_start_month=2,
    monthly_new_units=3,
    sales_price_per_unit=10.0,
    cogs_per_unit=4.0,
    sga_periods=(SgaPeriod(1, 1, 7.0), SgaPeriod(2, 3, 8.0)),
):
    return ModelInputs(
        model_period_months=model_period_months,
        sales_start_month=sales_start_month,
        monthly_new_units=monthly_new_units,
        sales_price_per_unit=sales_price_per_unit,
        cogs_per_unit=cogs_per_unit,
        sga_periods=sga_periods,
    )


def test_monthly_results_apply_start_month_accumulate_units_and_calculate_financials():
    results = calculate_monthly_results(_inputs())

    assert [
        (
            result.month,
            result.new_units,
            result.active_units,
            result.sales,
            result.cogs,
            result.gross_profit,
            result.sga,
            result.ebitda,
        )
        for result in results
    ] == [
        (1, 0, 0, 0.0, 0.0, 0.0, 7.0, -7.0),
        (2, 3, 3, 30.0, 12.0, 18.0, 8.0, 10.0),
        (3, 3, 6, 60.0, 24.0, 36.0, 8.0, 28.0),
    ]
    assert results[1].ebitda_margin == pytest.approx(1 / 3)


def test_monthly_results_allow_sales_to_start_after_forecast():
    results = calculate_monthly_results(
        _inputs(sales_start_month=4)
    )

    assert [result.new_units for result in results] == [0, 0, 0]
    assert [result.active_units for result in results] == [0, 0, 0]
    assert [result.sales for result in results] == [0.0, 0.0, 0.0]


def test_annual_results_sum_full_year_and_final_partial_year():
    inputs = _inputs(
        model_period_months=13,
        sales_start_month=1,
        monthly_new_units=2,
        sales_price_per_unit=10.0,
        cogs_per_unit=4.0,
        sga_periods=(SgaPeriod(1, 12, 5.0), SgaPeriod(13, 13, 7.0)),
    )
    annual = calculate_annual_results(calculate_monthly_results(inputs))

    assert len(annual) == 2
    assert (
        annual[0].year,
        annual[0].sales,
        annual[0].cogs,
        annual[0].gross_profit,
        annual[0].sga,
        annual[0].ebitda,
    ) == (1, 1560.0, 624.0, 936.0, 60.0, 876.0)
    assert (
        annual[1].year,
        annual[1].sales,
        annual[1].cogs,
        annual[1].gross_profit,
        annual[1].sga,
        annual[1].ebitda,
    ) == (2, 260.0, 104.0, 156.0, 7.0, 149.0)
    assert annual[1].ebitda_margin == pytest.approx(149 / 260)


def test_annual_ebitda_margin_is_none_when_sales_are_zero():
    zero_sales_month = MonthlyResult(1, 0, 0, 0, 0, 0, 2, -2)

    annual = calculate_annual_results((zero_sales_month,))[0]

    assert annual.ebitda == -2
    assert annual.ebitda_margin is None


def test_sga_period_boundaries_are_inclusive():
    periods = (SgaPeriod(1, 2, 10.0), SgaPeriod(3, 4, 20.0))

    assert [calculate_monthly_sga(month, periods) for month in range(1, 5)] == [
        10.0,
        10.0,
        20.0,
        20.0,
    ]


@pytest.mark.parametrize(
    ("model_period_months", "periods", "message"),
    [
        (0, (SgaPeriod(1, 1, 1.0),), "Model period must be positive"),
        (2, (), "SG&A periods must be defined"),
        (
            3,
            (SgaPeriod(1, 2, 1.0), SgaPeriod(2, 3, 2.0)),
            "consecutive and non-overlapping",
        ),
        (3, (SgaPeriod(1, 2, 1.0),), "cover the entire model duration"),
        (2, (SgaPeriod(1, 3, 1.0),), "cover the entire model duration"),
        (2, (SgaPeriod(2, 2, 1.0),), "consecutive and non-overlapping"),
        (1, (SgaPeriod(1, 0, 1.0),), "Invalid SG&A period duration"),
        (1, (SgaPeriod(1, 1, -1.0),), "finite and nonnegative"),
        (1, (SgaPeriod(1, 1, math.inf),), "finite and nonnegative"),
        (1, (SgaPeriod(1, 1, math.nan),), "finite and nonnegative"),
    ],
)
def test_sga_period_validation_rejects_invalid_coverage_or_values(
    model_period_months, periods, message
):
    with pytest.raises(ValueError, match=message):
        validate_sga_periods(model_period_months, periods)


def test_monthly_sga_lookup_rejects_uncovered_month():
    with pytest.raises(ValueError, match="No SG&A period defined for month 3"):
        calculate_monthly_sga(3, (SgaPeriod(1, 2, 10.0),))


def test_break_even_units_rounds_up_and_sales_use_unit_price():
    inputs = _inputs(
        sga_periods=(SgaPeriod(1, 3, 13.0),),
    )

    assert calculate_break_even_units(inputs, 2) == 3
    assert calculate_break_even_sales(inputs, 2) == 30.0


def test_zero_sga_has_zero_break_even_units_even_without_positive_margin():
    inputs = _inputs(
        sales_price_per_unit=4.0,
        cogs_per_unit=5.0,
        sga_periods=(SgaPeriod(1, 3, 0.0),),
    )

    assert calculate_break_even_units(inputs, 2) == 0
    assert calculate_break_even_sales(inputs, 2) == 0.0


@pytest.mark.parametrize("gross_profit_per_unit", [0.0, -1.0])
def test_nonpositive_unit_contribution_with_positive_sga_has_no_break_even(
    gross_profit_per_unit
):
    inputs = _inputs(
        sales_price_per_unit=10.0,
        cogs_per_unit=10.0 - gross_profit_per_unit,
        sga_periods=(SgaPeriod(1, 3, 5.0),),
    )

    assert calculate_break_even_units(inputs, 2) is None
    assert calculate_break_even_sales(inputs, 2) is None


def test_break_even_scenarios_include_zero_step_maximum_and_exact_threshold():
    inputs = _inputs(sga_periods=(SgaPeriod(1, 3, 13.0),))

    results = calculate_break_even_results(
        inputs,
        month=2,
        max_units=10,
        unit_step=4,
    )

    assert [result.active_units for result in results] == [0, 3, 4, 8, 10]
    assert [result.ebitda for result in results] == [-13.0, 5.0, 11.0, 35.0, 47.0]


def test_break_even_scenarios_do_not_insert_threshold_above_maximum():
    inputs = _inputs(sga_periods=(SgaPeriod(1, 3, 13.0),))

    results = calculate_break_even_results(
        inputs,
        month=2,
        max_units=2,
        unit_step=1,
    )

    assert [result.active_units for result in results] == [0, 1, 2]


@pytest.mark.parametrize(
    ("max_units", "unit_step", "message"),
    [(-1, 1, "Maximum units must be nonnegative"), (10, 0, "Unit step must be positive")],
)
def test_break_even_scenarios_validate_range(
    max_units, unit_step, message
):
    with pytest.raises(ValueError, match=message):
        calculate_break_even_results(
            _inputs(), month=2, max_units=max_units, unit_step=unit_step
        )


@pytest.mark.parametrize("month", [0, 4])
def test_break_even_units_rejects_month_outside_model(month):
    with pytest.raises(ValueError, match="outside the model period"):
        calculate_break_even_units(_inputs(), month)


def test_time_based_break_even_functions_find_first_and_sustained_months():
    results = (
        MonthlyResult(1, 0, 0, 0, 0, 0, 10, -10),
        MonthlyResult(2, 0, 1, 10, 4, 6, 6, 0),
        MonthlyResult(3, 0, 2, 20, 8, 12, 7, 5),
        MonthlyResult(4, 0, 3, 30, 12, 18, 20, -2),
        MonthlyResult(5, 0, 4, 40, 16, 24, 20, 4),
        MonthlyResult(6, 0, 5, 50, 20, 30, 20, 10),
    )

    assert calculate_break_even_month(results) == 2
    assert calculate_sustained_break_even_month(results) == 5


def test_cumulative_break_even_finds_recovery_and_none_when_not_reached():
    recovered = (
        MonthlyResult(1, 0, 0, 0, 0, 0, 10, -10),
        MonthlyResult(2, 0, 1, 10, 4, 6, 0, 6),
        MonthlyResult(3, 0, 2, 20, 8, 12, 7, 5),
    )
    not_recovered = recovered[:2]

    assert calculate_cumulative_break_even_month(recovered) == 3
    assert calculate_cumulative_break_even_month(not_recovered) is None


def test_time_break_even_functions_return_none_when_no_month_reaches_break_even():
    results = (
        MonthlyResult(1, 0, 0, 0, 0, 0, 10, -10),
        MonthlyResult(2, 0, 1, 10, 4, 6, 8, -2),
    )

    assert calculate_break_even_month(results) is None
    assert calculate_sustained_break_even_month(results) is None
    assert calculate_cumulative_break_even_month(results) is None
