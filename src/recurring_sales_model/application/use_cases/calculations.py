# --- src/application/use_cases/calculations.py

from math import ceil, isfinite

from src.recurring_sales_model.application.use_cases.models import (
    ModelInputs,
    MonthlyResult,
    AnnualResult,
    BreakEvenResult,
    MonthlyBreakEvenResult,
    SgaPeriod,
)


# --- SG&A CALCULATIONS


def validate_sga_periods(
        model_period_months: int,
        sga_periods: tuple[SgaPeriod, ...],
) -> None:
    """Validate complete, non-overlapping SG&A coverage."""

    if model_period_months <= 0:
        raise ValueError("Model period must be positive.")

    if not sga_periods:
        raise ValueError("SG&A periods must be defined.")

    expected_start_month = 1

    for period in sga_periods:

        if period.start_month != expected_start_month:
            raise ValueError(
                "SG&A periods must be consecutive "
                "and non-overlapping."
            )

        if period.end_month < period.start_month:
            raise ValueError(
                "Invalid SG&A period duration."
            )

        if (
                not isfinite(period.monthly_sga)
                or period.monthly_sga < 0
        ):
            raise ValueError(
                "Monthly SG&A must be finite "
                "and nonnegative."
            )

        expected_start_month = period.end_month + 1

    if expected_start_month != model_period_months + 1:
        raise ValueError(
            "SG&A periods must cover the entire "
            "model duration."
        )


def calculate_monthly_sga(
        month: int,
        sga_periods: tuple[SgaPeriod, ...],
) -> float:
    """Return the SG&A applicable to the specified month."""

    for period in sga_periods:

        if period.start_month <= month <= period.end_month:
            return period.monthly_sga

    raise ValueError(
        f"No SG&A period defined for month {month}."
    )


# --- SHARED FINANCIAL CALCULATIONS


def _calculate_financial_result(
        inputs: ModelInputs,
        active_units: int,
        monthly_sga: float,
) -> BreakEvenResult:
    """Calculate financial performance at a given volume."""

    sales = (
            active_units
            * inputs.sales_price_per_unit
    )

    cogs = (
            active_units
            * inputs.cogs_per_unit
    )

    gross_profit = sales - cogs

    ebitda = gross_profit - monthly_sga

    return BreakEvenResult(
        active_units=active_units,
        sales=sales,
        cogs=cogs,
        gross_profit=gross_profit,
        sga=monthly_sga,
        ebitda=ebitda,
    )


# --- MONTHLY FORECAST


def calculate_monthly_results(
        inputs: ModelInputs,
) -> tuple[MonthlyResult, ...]:
    """Calculate monthly financial performance."""

    validate_sga_periods(
        model_period_months=inputs.model_period_months,
        sga_periods=inputs.sga_periods,
    )

    results: list[MonthlyResult] = []

    active_units = 0

    for month in range(
            1,
            inputs.model_period_months + 1,
    ):
        new_units = (
            inputs.monthly_new_units
            if month >= inputs.sales_start_month
            else 0
        )

        active_units += new_units

        monthly_sga = calculate_monthly_sga(
            month=month,
            sga_periods=inputs.sga_periods,
        )

        financial_result = _calculate_financial_result(
            inputs=inputs,
            active_units=active_units,
            monthly_sga=monthly_sga,
        )

        results.append(
            MonthlyResult(
                month=month,
                new_units=new_units,
                active_units=active_units,
                sales=financial_result.sales,
                cogs=financial_result.cogs,
                gross_profit=financial_result.gross_profit,
                sga=financial_result.sga,
                ebitda=financial_result.ebitda,
            )
        )

    return tuple(results)


# --- ANNUAL FORECAST


def calculate_annual_results(
        monthly_results: tuple[MonthlyResult, ...],
) -> tuple[AnnualResult, ...]:
    """Aggregate monthly financial results by model year."""

    results: list[AnnualResult] = []

    for start in range(
            0,
            len(monthly_results),
            12,
    ):
        months = monthly_results[start:start + 12]

        year = start // 12 + 1

        results.append(
            AnnualResult(
                year=year,
                sales=sum(m.sales for m in months),
                cogs=sum(m.cogs for m in months),
                gross_profit=sum(
                    m.gross_profit for m in months
                ),
                sga=sum(m.sga for m in months),
                ebitda=sum(m.ebitda for m in months),
            )
        )

    return tuple(results)


# --- VOLUME-BASED BREAK-EVEN CALCULATIONS


def calculate_break_even_units(
        inputs: ModelInputs,
        month: int,
) -> int | None:
    """Calculate minimum break-even units for a given month."""

    if not 1 <= month <= inputs.model_period_months:
        raise ValueError(
            f"Month {month} is outside the model period."
        )

    monthly_sga = calculate_monthly_sga(
        month=month,
        sga_periods=inputs.sga_periods,
    )

    if monthly_sga == 0:
        return 0

    gross_profit_per_unit = inputs.gross_profit_per_unit

    if gross_profit_per_unit <= 0:
        return None

    return ceil(
        monthly_sga / gross_profit_per_unit
    )


def calculate_break_even_sales(
        inputs: ModelInputs,
        month: int,
) -> float | None:
    """Calculate monthly sales required for break-even."""

    break_even_units = calculate_break_even_units(
        inputs=inputs,
        month=month,
    )

    if break_even_units is None:
        return None

    return (
            break_even_units
            * inputs.sales_price_per_unit
    )


def calculate_monthly_break_even_results(
        inputs: ModelInputs,
        monthly_results: tuple[MonthlyResult, ...],
) -> tuple[MonthlyBreakEvenResult, ...]:
    """Pair each forecast month with its applicable volume threshold."""

    validate_sga_periods(
        model_period_months=inputs.model_period_months,
        sga_periods=inputs.sga_periods,
    )

    if len(monthly_results) != inputs.model_period_months:
        raise ValueError(
            "Monthly results must cover the entire model duration."
        )

    results: list[MonthlyBreakEvenResult] = []

    for expected_month, monthly_result in enumerate(
            monthly_results,
            start=1,
    ):
        if monthly_result.month != expected_month:
            raise ValueError(
                "Monthly results must be in chronological order "
                "and cover each model month exactly once."
            )

        applicable_sga = calculate_monthly_sga(
            month=expected_month,
            sga_periods=inputs.sga_periods,
        )

        if monthly_result.sga != applicable_sga:
            raise ValueError(
                "Monthly result SG&A must match the model inputs."
            )

        results.append(
            MonthlyBreakEvenResult(
                month=expected_month,
                active_units=monthly_result.active_units,
                monthly_sga=applicable_sga,
                break_even_units=calculate_break_even_units(
                    inputs=inputs,
                    month=expected_month,
                ),
                ebitda=monthly_result.ebitda,
            )
        )

    return tuple(results)


def calculate_break_even_results(
        inputs: ModelInputs,
        month: int,
        max_units: int = 10_000,
        unit_step: int = 100,
) -> tuple[BreakEvenResult, ...]:
    """Calculate financial performance across unit volumes."""

    if max_units < 0:
        raise ValueError(
            "Maximum units must be nonnegative."
        )

    if unit_step <= 0:
        raise ValueError(
            "Unit step must be positive."
        )

    break_even_units = calculate_break_even_units(
        inputs=inputs,
        month=month,
    )

    monthly_sga = calculate_monthly_sga(
        month=month,
        sga_periods=inputs.sga_periods,
    )

    unit_values = set(
        range(
            0,
            max_units + 1,
            unit_step,
        )
    )

    unit_values.add(max_units)

    if (
            break_even_units is not None
            and break_even_units <= max_units
    ):
        unit_values.add(break_even_units)

    return tuple(
        _calculate_financial_result(
            inputs=inputs,
            active_units=active_units,
            monthly_sga=monthly_sga,
        )
        for active_units in sorted(unit_values)
    )


# --- TIME-BASED BREAK-EVEN CALCULATIONS


def calculate_break_even_month(
        monthly_results: tuple[MonthlyResult, ...],
) -> int | None:
    """Return the first month with nonnegative EBITDA."""

    return next(
        (
            result.month
            for result in monthly_results
            if result.ebitda >= 0
        ),
        None,
    )


def calculate_sustained_break_even_month(
        monthly_results: tuple[MonthlyResult, ...],
) -> int | None:
    """Return the first month of sustained break-even."""

    sustained_month: int | None = None

    for result in reversed(monthly_results):

        if result.ebitda < 0:
            break

        sustained_month = result.month

    return sustained_month


def calculate_cumulative_break_even_month(
        monthly_results: tuple[MonthlyResult, ...],
) -> int | None:
    """Return the first month with nonnegative cumulative EBITDA."""

    cumulative_ebitda = 0.0

    for result in monthly_results:

        cumulative_ebitda += result.ebitda

        if cumulative_ebitda >= 0:
            return result.month

    return None
