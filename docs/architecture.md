# Software architecture

## Scope and evidence

This page describes the source structure inspected on 2026-12-21, including the break-even presentation enhancement in this working change. Relationships below are based on static source inspection. Historical AppTest and loopback-startup evidence is identified separately in the [repository audit](repository-audit.md).

## Overview

The application is a modular Streamlit analytics application with functional decomposition and frozen dataclass records. The source does not establish a formal Clean Architecture, Hexagonal Architecture or Domain-Driven Design implementation. The `infrastructure` and `interface_adapters` directories contain package scaffolding, but no active infrastructure services, controllers, presenters or view-model implementations were identified.

![UML component diagram showing the application modules and static dependencies](diagrams/components.svg)

The diagram’s arrows are UML usage dependencies derived from imports. They do not indicate deployment, parallel execution or a complete runtime data-flow trace. Editable source: [components.puml](diagrams/components.puml).

## Components and responsibilities

| Area | Source | Responsibility |
|---|---|---|
| Entry point | [`src/recurring_sales_model/main/main.py`](../src/recurring_sales_model/main/main.py) | Calls `run_app()` when executed as the script. |
| Streamlit initialization | [`src/recurring_sales_model/gui/streamlit/app.py`](../src/recurring_sales_model/gui/streamlit/app.py) | Configures the page, resolves the packaged favicon relative to the module, sets the title and calls `render_main_page()`. |
| Input controls | [`main_screen/subsection_inputs.py`](../src/recurring_sales_model/gui/streamlit/main_screen/subsection_inputs.py) | Collects time, commercial and SG&A assumptions and returns `ModelInputs`. |
| SG&A controls | [`main_screen/subsection_inputs_sga.py`](../src/recurring_sales_model/gui/streamlit/main_screen/subsection_inputs_sga.py) | Builds six-month SG&A periods and previews the profile. |
| Orchestration | [`main_screen/main_page_renderer.py`](../src/recurring_sales_model/gui/streamlit/main_screen/main_page_renderer.py) | Calls monthly and annual calculations, runs break-even scenario orchestration, transforms results and coordinates output sections. |
| Analytical functions | [`application/use_cases/calculations.py`](../src/recurring_sales_model/application/use_cases/calculations.py) | Validates SG&A coverage and calculates monthly, annual, reference-volume, monthly-volume-comparison and time-based break-even results. It imports model records and standard-library math only, so its functions can be called without Streamlit. |
| Model records | [`application/use_cases/models.py`](../src/recurring_sales_model/application/use_cases/models.py) | Defines frozen `SgaPeriod`, `ModelInputs`, `MonthlyResult`, `AnnualResult`, `BreakEvenResult` and `MonthlyBreakEvenResult` dataclasses. |
| Presentation helpers | [`main_screen/call_use_cases.py`](../src/recurring_sales_model/gui/streamlit/main_screen/call_use_cases.py), [`subsection_out_metric_cards.py`](../src/recurring_sales_model/gui/streamlit/main_screen/subsection_out_metric_cards.py) | Selects reference-month scenario ranges and builds an annual Pandas table. Page orchestration passes shared break-even summary values to metric and chart renderers. |
| Charts and tables | [`main_screen/subsection_out_charts.py`](../src/recurring_sales_model/gui/streamlit/main_screen/subsection_out_charts.py), [`main_page_renderer.py`](../src/recurring_sales_model/gui/streamlit/main_screen/main_page_renderer.py) | Transforms monthly records to Pandas DataFrames and builds Altair charts, including monthly active units versus break-even requirements; the page renders annual and monthly tables. |
| Formatting | [`utils_chart.py`](../src/recurring_sales_model/gui/streamlit/utils_chart.py), [`utils_format.py`](../src/recurring_sales_model/gui/streamlit/utils_format.py) | Provides chart styling and Streamlit control/formatting helpers. |

## Execution and data flow

1. `main.py:main()` calls `app.py:run_app()`; `run_app()` configures Streamlit and calls `render_main_page()`.
2. `render_main_page()` calls `render_inputs()`. The input view returns a frozen `ModelInputs` record containing primitive values and a tuple of `SgaPeriod` records.
3. `calculate_monthly_results()` validates SG&A coverage, iterates 1-based forecast months and returns a tuple of `MonthlyResult` records.
4. `calculate_annual_results()` groups those records into model years and returns `AnnualResult` records. Page orchestration also calculates reference-month volume metrics, first and sustained EBITDA break-even months, and one `MonthlyBreakEvenResult` per forecast month.
5. `calculate_break_even_analysis()` uses the already calculated reference-month unit threshold to choose the sampled unit range and returns `BreakEvenResult` records.
6. Presentation converts records to Pandas DataFrames. Altair charts show monthly profit, the reference-month EBITDA/unit scenario, and forecast active units versus the monthly requirement. Streamlit displays grouped metric cards, an annual income statement and monthly detail.

The analytical functions use tuples, dataclasses and primitive numbers. Pandas and Altair are used in the UI/presentation code; they are not required by `calculations.py` itself.

## Dependencies, assets and packaging

`pyproject.toml` requires Python 3.12+, declares Streamlit and Pandas, constrains Altair to `>=6.4.0,<7.0`, and offers pytest in the `dev` extra. Setuptools package discovery includes the existing `src.*` namespace. The favicon is declared as package data at `src.recurring_sales_model` and resolved from `app.py` using a path relative to `__file__`. Historical wheel inspection confirmed that the favicon was included. No database or external service integration is declared or used by the inspected workflow.

## Validation and limitations

`validate_sga_periods()` rejects a nonpositive model length, missing periods, gaps/overlaps or out-of-order periods, invalid period duration, non-finite or negative SG&A, and incomplete coverage. `calculate_monthly_break_even_results()` additionally checks result count, chronological month numbering and per-month SG&A consistency. The Streamlit controls constrain interactive inputs; the `ModelInputs` dataclass does not perform general-purpose validation itself. Calculation functions raise `ValueError` for invalid SG&A lookup, month and scenario boundaries; the source contains no application-specific recovery or error presentation layer.

There is no persistence, authentication, upload/export workflow, configured hosting topology or production deployment configuration. The model’s financial and business limitations are detailed in [analytics-model.md](analytics-model.md).
