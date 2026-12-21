# src/gui/streamlit/call_use_cases.py

import pandas as pd

from src.recurring_sales_model.application.use_cases.calculations import calculate_break_even_units, \
    calculate_break_even_results
from src.recurring_sales_model.application.use_cases.models import AnnualResult, ModelInputs, MonthlyResult, \
    BreakEvenResult


def build_income_statement_dataframe(
        annual_results: tuple[AnnualResult, ...],
) -> pd.DataFrame:
    income_statement = pd.DataFrame(
        {
            f"Year {result.year}": [
                result.sales,
                result.cogs,
                result.gross_profit,
                result.sga,
                result.ebitda,
            ]
            for result in annual_results
        },
        index=[
            "Sales",
            "COGS",
            "Gross Profit",
            "SG&A",
            "EBITDA",
        ],
    )
    return income_statement


# gui/streamlit/call_use_cases.py

def calculate_break_even_analysis(
        inputs: ModelInputs,
        monthly_results: tuple[MonthlyResult, ...],
        reference_month: int,
) -> tuple[BreakEvenResult, ...]:
    break_even_units = calculate_break_even_units(
        inputs=inputs,
        month=reference_month,
    )

    max_units = max(
        1_000,
        monthly_results[-1].active_units,
        int((break_even_units or 0) * 1.5),
    )

    unit_step = max(
        1,
        max_units // 200,
    )

    return calculate_break_even_results(
        inputs=inputs,
        month=reference_month,
        max_units=max_units,
        unit_step=unit_step,
    )
