# Analytics model

## Purpose and evidence

This page documents the implemented deterministic monthly unit-sales and operating-performance model in [`calculations.py`](../src/recurring_sales_model/application/use_cases/calculations.py) and its records in [`models.py`](../src/recurring_sales_model/application/use_cases/models.py). The current Streamlit workflow and unit tests are cited where they clarify UI behavior or verification. The formulas below are source-derived; the example is calculated manually and is not an executed scenario.

## Inputs and conventions

Months are integer, 1-based model periods. The UI expresses price, COGS and SG&A with dollar formatting, but the model records do not declare a currency code, dates, inflation or a calendar start date. Unit counts are integer model units.

| Input | Meaning and unit | Interactive control | Record / validation |
|---|---|---|---|
| Forecast duration | Number of monthly periods | 12–60 months, step 12; default 36 | `ModelInputs.model_period_months`. `validate_sga_periods()` requires a positive value and complete SG&A coverage. |
| Sales start month | First 1-based month in which new units are added | 1 through forecast duration; default 2 | `ModelInputs.sales_start_month`. No separate calculation-layer range validation is defined. |
| New units per month | Units added in each month from the start month onward | 0–2,000, step 10; default 200 | `ModelInputs.monthly_new_units`. |
| Sales price per unit | Displayed dollar price per active unit per month | $0–$200, step $1; default $40 | `ModelInputs.sales_price_per_unit`. |
| COGS per unit | Displayed dollar cost per active unit per month | $0–$200, step $1; default $16 | `ModelInputs.cogs_per_unit`. |
| SG&A periods | Monthly SG&A applied to an inclusive month range | UI creates consecutive six-month ranges (last range may be shorter), $0–$250,000, step $5,000. Defaults begin at $45,000 and rise by $10,000 per six-month block, capped at $250,000. For the default 36-month model, the six period defaults are $45,000, $55,000, $65,000, $75,000, $85,000 and $95,000. | Tuple of `SgaPeriod(start_month, end_month, monthly_sga)`. `validate_sga_periods()` checks period order, adjacency, duration, finite nonnegative amounts and full forecast coverage. |

The owner confirms all displayed defaults are synthetic illustrative assumptions. They are not actual company financial information. A model result is a calculated outcome under the selected assumptions, not an actual business result.

`ModelInputs` and `SgaPeriod` are frozen dataclasses, but dataclass construction does not itself validate all fields. The Streamlit controls provide their displayed bounds. The calculation layer explicitly validates SG&A coverage before monthly forecasting and validates selected month/scenario bounds in break-even functions.

## Monthly forecast

Let \(t\) be a 1-based month, \(s\) the configured sales start month, \(n\) new units per month, and \(A_0=0\). The code in `calculate_monthly_results()` applies:

\[
N_t = \begin{cases} n & t \ge s \\ 0 & t < s \end{cases}
\qquad
A_t = A_{t-1} + N_t
\]

New units are included in the active-unit count for the same month. There is no churn, expiration or unit removal, so each added unit remains active for every later model month.

For price \(p\), COGS per unit \(c\), and SG&A \(g_t\) selected for month \(t\):

\[
Sales_t = A_t p
\]
\[
COGS_t = A_t c
\]
\[
GrossProfit_t = Sales_t - COGS_t = A_t(p-c)
\]
\[
EBITDA_t = GrossProfit_t - g_t
\]

`MonthlyResult` stores month, new units, active units, sales, COGS, gross profit, SG&A and EBITDA. Its EBITDA margin is (EBITDA_t / Sales_t) when sales are nonzero and `None` otherwise. The model uses floating-point values for financial amounts and does not round calculations. The UI formats displayed currency to whole dollars in tables/charts and displays some unit-economics metrics to two decimal places or one decimal percent.

## Annual aggregation

`calculate_annual_results()` slices the monthly result tuple in consecutive groups of up to 12 records. The first group is model year 1; a final group shorter than 12 months is still emitted as the next model year. For each group it sums monthly sales, COGS, gross profit, SG&A and EBITDA. Annual EBITDA margin is annual EBITDA divided by annual sales, or `None` when annual sales are zero.

These are totals over each model-year period. The application does not annualize a monthly run rate and does not calculate ARR.

## Break-even calculations

### Volume break-even

For a selected month with monthly SG&A (g) and unit contribution (m=p-c), `calculate_break_even_units()` behaves as follows:

1. Reject a month outside 1 through the configured model duration.
2. Return 0 when SG&A is zero.
3. Return `None` when unit contribution is zero or negative and SG&A is positive.
4. Otherwise return the smallest whole unit count covering SG&A:

\[
BreakEvenUnits_t = \left\lceil\frac{g_t}{p-c}\right\rceil
\]

`calculate_break_even_sales()` multiplies the returned unit count by the sales price. Because units are rounded up, the sales threshold may exceed the exact SG&A amount. Zero SG&A returns zero sales. If unit break-even is `None`, break-even sales is also `None`.

When SG&A is zero, the existing calculation returns zero break-even units even when unit gross profit is zero or negative. Zero units then produce nonnegative EBITDA, but with negative gross profit per unit, adding units produces losses. This is zero-volume feasibility rather than a conventional minimum-volume threshold; the GUI calls out this edge case.

`calculate_break_even_results()` samples EBITDA at unit counts from zero in `unit_step` increments through `max_units`, always includes `max_units`, and adds the exact break-even unit count when it exists and is within the maximum. It rejects a negative maximum and a nonpositive step. The UI’s `calculate_break_even_analysis()` chooses a maximum of at least 1,000 units, the forecast-ending active units, or 1.5 times a reachable break-even threshold; it derives a step intended to produce about 200 points.

### Time break-even

- `calculate_break_even_month()` returns the first month whose monthly EBITDA is nonnegative, or `None` when none is.
- `calculate_sustained_break_even_month()` scans backward and returns the first month in the final consecutive run of nonnegative monthly EBITDA, through the end of the modeled forecast. It does not imply profitability beyond that horizon.
- `calculate_cumulative_break_even_month()` sums EBITDA from model month 1 and returns the first month where cumulative EBITDA is nonnegative, or `None` if the sequence never reaches zero. It is defined and tested but is not called by the current UI.

### Monthly volume comparison

`calculate_monthly_break_even_results()` pairs each monthly forecast result with the applicable SG&A and break-even unit requirement. It checks that monthly results cover the input horizon in chronological order and that their SG&A values match the input periods. A `None` unit requirement remains missing in chart data; it is not drawn as zero.

The Streamlit Results section separates commercial performance, reference-month volume break-even, and time-based break-even. The volume cards and the EBITDA-versus-units chart use the final modeled month as their reference month. The forecast comparison chart shows actual active units against the monthly requirement, so a six-month SG&A step can raise the requirement and cause EBITDA to become negative after an earlier positive month. With positive unit gross profit, falling below the requirement corresponds to negative monthly EBITDA; meeting or exceeding it corresponds to nonnegative monthly EBITDA. First and sustained break-even markers distinguish an initial crossing from the final uninterrupted run of nonnegative months.

The current UI presents first and sustained monthly EBITDA break-even, reference-month break-even units and sales, a reference-month unit/EBITDA scenario, and monthly active units against monthly break-even requirements. It does not present cumulative EBITDA break-even.

## Manually calculated illustrative example

Assume a three-month forecast, sales start in month 2, three new units per month, price $10 per unit per month, COGS $4 per unit per month, and monthly SG&A of $13. These values are synthetic and illustrative.

| Month | New units | Active units | Sales | COGS | Gross profit | SG&A | EBITDA |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0 | 0 | $0 | $0 | $0 | $13 | -$13 |
| 2 | 3 | 3 | $30 | $12 | $18 | $13 | $5 |
| 3 | 3 | 6 | $60 | $24 | $36 | $13 | $23 |

Month 2 arithmetic: \(A_2 = 0 + 3 = 3\); sales \(=3\times\$10=\$30\); COGS \(=3\times\$4=\$12\); gross profit \(=\$18\); EBITDA \(=\$18-\$13=\$5\). Volume break-even is \(\lceil 13/(10-4) \rceil = 3\) units, and break-even sales are \(3\times\$10=\$30\). This is a manual illustration, not a newly executed simulation. It corresponds to the independent expectations in `test_break_even_units_rounds_up_and_sales_use_unit_price` and the formula coverage in `test_monthly_results_apply_start_month_accumulate_units_and_calculate_financials` in [`tests/test_calculations.py`](../tests/test_calculations.py).

## Workflow and verification

![Activity diagram for the current input, calculation, aggregation and presentation workflow](diagrams/analytics-workflow-activity.svg)

The editable activity-diagram source is [analytics-workflow-activity.puml](diagrams/analytics-workflow-activity.puml). The diagram follows the current UI call path; it does not add churn, cash flow or other calculations.

The analytical suite covers monthly start timing, unit accumulation and financial outputs; annual aggregation and a final partial year; SG&A lookup and validation boundaries; break-even units, sales, sampled scenarios, first/sustained/cumulative time break-even, monthly threshold boundaries, duration variation, and unreachable cases. The regression scenario independently specifies a 36-month schedule with SG&A of $45,000, $55,000, $75,000, $85,000, $105,000 and $115,000 for successive six-month periods. It is a test fixture, not the application default schedule. Expected values are explicitly stated rather than generated by the production calculations. The enhanced suite passed 40 tests during this implementation verification. This is focused coverage, not proof of comprehensive numerical correctness or business suitability.

## Limitations

- Calculations are deterministic and use fixed assumptions for each scenario; no stochastic forecasting is implemented.
- Units do not churn or expire.
- Revenue/sales is a model-period calculation from active units and price; the application does not model invoice timing or cash collections.
- No ARR, customer lifetime value, discounted cash flow, taxes, financing, depreciation or broader cash-flow statement is calculated.
- Financial arithmetic uses Python floating-point values. There is no explicit currency precision or rounding step in the calculation functions; display formatting is separate.
- General validation of `ModelInputs` is limited. SG&A period validity and several break-even boundaries are checked, while direct programmatic callers can construct other out-of-range input values.
- Synthetic defaults and outputs are examples for scenario analysis, not actual business results.
