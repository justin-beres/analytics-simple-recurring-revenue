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
    calculate_monthly_break_even_results,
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


def _reference_break_even_scenario():
    sga_amounts = (45_000, 55_000, 75_000, 85_000, 105_000, 115_000)
    sga_periods = tuple(
        SgaPeriod(
            start_month=index * 6 + 1,
            end_month=index * 6 + 6,
            monthly_sga=amount,
        )
        for index, amount in enumerate(sga_amounts)
    )
    inputs = ModelInputs(
        model_period_months=36,
        sales_start_month=3,
        monthly_new_units=200,
        sales_price_per_unit=40,
        cogs_per_unit=16,
        sga_periods=sga_periods,
    )
    return inputs, calculate_monthly_results(inputs)


def test_variable_sga_break_even_regression_scenario():
    inputs, monthly = _reference_break_even_scenario()
    comparison = calculate_monthly_break_even_results(inputs, monthly)

    assert [
        (result.month, result.break_even_units)
        for result in comparison
        if result.month in (1, 6, 7, 12, 13, 18, 19, 24, 25, 30, 31, 36)
    ] == [
        (1, 1875),
        (6, 1875),
        (7, 2292),
        (12, 2292),
        (13, 3125),
        (18, 3125),
        (19, 3542),
        (24, 3542),
        (25, 4375),
        (30, 4375),
        (31, 4792),
        (36, 4792),
    ]
    assert [
        (monthly[month - 1].active_units, monthly[month - 1].gross_profit,
         monthly[month - 1].sga, monthly[month - 1].ebitda)
        for month in (16, 17, 18, 19, 20, 21, 36)
    ] == [
        (2800, 67200, 75000, -7800),
        (3000, 72000, 75000, -3000),
        (3200, 76800, 75000, 1800),
        (3400, 81600, 85000, -3400),
        (3600, 86400, 85000, 1400),
        (3800, 91200, 85000, 6200),
        (6800, 163200, 115000, 48200),
    ]

    assert calculate_break_even_units(inputs, 36) == 4792
    assert calculate_break_even_sales(inputs, 36) == 191680
    assert calculate_break_even_month(monthly) == 18
    assert calculate_sustained_break_even_month(monthly) == 20
    assert monthly[35].gross_profit - monthly[35].sga == 48200
    assert 4792 * inputs.gross_profit_per_unit - 115000 == 8


def test_monthly_break_even_results_reject_incomplete_or_inconsistent_results():
    inputs, monthly = _reference_break_even_scenario()

    with pytest.raises(ValueError, match="cover the entire model duration"):
        calculate_monthly_break_even_results(inputs, monthly[:-1])

    out_of_order = (monthly[1], monthly[0], *monthly[2:])
    with pytest.raises(ValueError, match="chronological order"):
        calculate_monthly_break_even_results(inputs, out_of_order)

    mismatched_sga = (
        MonthlyResult(1, 0, 0, 0, 0, 0, 1, -1),
        *monthly[1:],
    )
    with pytest.raises(ValueError, match="SG&A must match"):
        calculate_monthly_break_even_results(inputs, mismatched_sga)


@pytest.mark.parametrize("duration", [12, 24, 36, 60])
def test_reference_month_and_monthly_break_even_results_follow_duration(duration):
    periods = tuple(
        SgaPeriod(start, min(start + 5, duration), 100.0)
        for start in range(1, duration + 1, 6)
    )
    inputs = _inputs(
        model_period_months=duration,
        sales_start_month=1,
        monthly_new_units=1,
        sales_price_per_unit=10,
        cogs_per_unit=0,
        sga_periods=periods,
    )
    monthly = calculate_monthly_results(inputs)
    comparison = calculate_monthly_break_even_results(inputs, monthly)
    reference_month = inputs.model_period_months

    assert reference_month == duration
    assert comparison[-1].month == duration
    assert comparison[-1].break_even_units == 10
    assert monthly[-1].month == duration


def test_constant_sga_with_increasing_units_has_matching_first_and_sustained_month():
    inputs = _inputs(
        model_period_months=12,
        sales_start_month=1,
        monthly_new_units=1,
        sales_price_per_unit=10,
        cogs_per_unit=0,
        sga_periods=(SgaPeriod(1, 12, 30),),
    )
    monthly = calculate_monthly_results(inputs)

    assert calculate_break_even_units(inputs, 12) == 3
    assert calculate_break_even_month(monthly) == 3
    assert calculate_sustained_break_even_month(monthly) == 3


def test_break_even_not_reached_and_final_month_can_be_sustained():
    no_break_even = _inputs(
        sales_start_month=4,
        monthly_new_units=0,
        sga_periods=(SgaPeriod(1, 3, 10),),
    )
    no_break_even_results = calculate_monthly_results(no_break_even)
    assert calculate_break_even_month(no_break_even_results) is None
    assert calculate_sustained_break_even_month(no_break_even_results) is None

    final_month = _inputs(
        sales_start_month=3,
        monthly_new_units=1,
        sales_price_per_unit=10,
        cogs_per_unit=0,
        sga_periods=(SgaPeriod(1, 3, 10),),
    )
    final_results = calculate_monthly_results(final_month)
    assert final_results[-1].ebitda == 0
    assert calculate_break_even_month(final_results) == 3
    assert calculate_sustained_break_even_month(final_results) == 3


def test_zero_sga_zero_and_negative_unit_margin_preserve_existing_policy():
    zero_margin = _inputs(
        sales_price_per_unit=10,
        cogs_per_unit=10,
        sga_periods=(SgaPeriod(1, 3, 0),),
    )
    negative_margin = _inputs(
        sales_price_per_unit=4,
        cogs_per_unit=5,
        sga_periods=(SgaPeriod(1, 3, 0),),
    )

    assert calculate_break_even_units(zero_margin, 2) == 0
    assert calculate_break_even_sales(zero_margin, 2) == 0
    assert calculate_break_even_units(negative_margin, 2) == 0
    assert calculate_break_even_sales(negative_margin, 2) == 0


def test_monthly_comparison_keeps_unreachable_volume_threshold_missing():
    inputs = _inputs(
        sales_price_per_unit=10,
        cogs_per_unit=10,
        sga_periods=(SgaPeriod(1, 3, 5),),
    )
    monthly = calculate_monthly_results(inputs)

    comparison = calculate_monthly_break_even_results(inputs, monthly)

    assert [result.break_even_units for result in comparison] == [
        None,
        None,
        None,
    ]


def test_exact_zero_ebitda_is_break_even_and_nonpositive_margin_with_sga_is_unreachable():
    exact = _inputs(
        model_period_months=1,
        sales_start_month=1,
        monthly_new_units=1,
        sales_price_per_unit=10,
        cogs_per_unit=0,
        sga_periods=(SgaPeriod(1, 1, 10),),
    )
    exact_results = calculate_monthly_results(exact)
    assert exact_results[0].ebitda == 0
    assert calculate_break_even_month(exact_results) == 1
    assert calculate_sustained_break_even_month(exact_results) == 1

    zero_margin = _inputs(
        sales_price_per_unit=10,
        cogs_per_unit=10,
        sga_periods=(SgaPeriod(1, 3, 1),),
    )
    negative_margin = _inputs(
        sales_price_per_unit=4,
        cogs_per_unit=5,
        sga_periods=(SgaPeriod(1, 3, 1),),
    )
    assert calculate_break_even_units(zero_margin, 1) is None
    assert calculate_break_even_units(negative_margin, 1) is None
