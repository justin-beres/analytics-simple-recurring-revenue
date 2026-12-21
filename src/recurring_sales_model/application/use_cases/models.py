# src/application/use_cases/models.py

from dataclasses import dataclass


@dataclass(frozen=True)
class SgaPeriod:
    start_month: int
    end_month: int
    monthly_sga: float


@dataclass(frozen=True)
class ModelInputs:
    model_period_months: int
    sales_start_month: int
    monthly_new_units: int
    sales_price_per_unit: float
    cogs_per_unit: float
    # monthly_sga: float
    sga_periods: tuple[SgaPeriod, ...]

    @property
    def gross_profit_per_unit(self) -> float:
        return self.sales_price_per_unit - self.cogs_per_unit

    @property
    def gross_profit_margin(self) -> float | None:
        if self.sales_price_per_unit == 0:
            return None

        return (
                self.gross_profit_per_unit
                / self.sales_price_per_unit
        )


@dataclass(frozen=True)
class BreakEvenResult:
    active_units: int
    sales: float
    cogs: float
    gross_profit: float
    sga: float
    ebitda: float


@dataclass(frozen=True)
class MonthlyBreakEvenResult:
    month: int
    active_units: int
    monthly_sga: float
    break_even_units: int | None
    ebitda: float


@dataclass(frozen=True)
class MonthlyResult:
    month: int
    new_units: int
    active_units: int
    sales: float
    cogs: float
    gross_profit: float
    sga: float
    ebitda: float

    @property
    def ebitda_margin(self) -> float | None:
        if self.sales == 0:
            return None

        return self.ebitda / self.sales


@dataclass(frozen=True)
class AnnualResult:
    year: int
    sales: float
    cogs: float
    gross_profit: float
    sga: float
    ebitda: float

    @property
    def ebitda_margin(self) -> float | None:
        if self.sales == 0:
            return None

        return self.ebitda / self.sales
