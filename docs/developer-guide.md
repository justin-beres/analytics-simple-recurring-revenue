# Developer guide

## Prerequisites and environment

The project declares Python 3.12 or later in [`pyproject.toml`](../pyproject.toml). Use an isolated virtual environment from the repository root. The commands below are the documented development setup; a clean-environment installation of all dependencies was not performed in the accepted hardening checks.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

On macOS or Linux, activate with `source .venv/bin/activate`. The `dev` extra declares pytest. The editable package install uses Setuptools and preserves the existing `src.*` namespace. In the hardening engagement, `python -m pip install --no-deps -e .` succeeded in the existing environment; source, editable and extracted-wheel AppTest checks then resolved the favicon. That does not establish compatibility for every platform or clean installation environment.

## Repository map

| Path | Role |
|---|---|
| `src/recurring_sales_model/main/main.py` | Streamlit script entry point. |
| `src/recurring_sales_model/gui/streamlit/app.py` | Page configuration, module-relative favicon and top-level title. |
| `src/recurring_sales_model/gui/streamlit/main_screen/subsection_inputs.py` | Time, commercial and SG&A input composition. |
| `src/recurring_sales_model/gui/streamlit/main_screen/subsection_inputs_sga.py` | SG&A interval controls and profile visualization. |
| `src/recurring_sales_model/application/use_cases/models.py` | Frozen model-input and result dataclasses. |
| `src/recurring_sales_model/application/use_cases/calculations.py` | SG&A validation, monthly and annual calculations, and break-even functions. |
| `src/recurring_sales_model/gui/streamlit/main_screen/main_page_renderer.py` | Coordinates calculations and result presentation. |
| `src/recurring_sales_model/gui/streamlit/main_screen/call_use_cases.py` | Break-even scenario sampling and annual table construction. |
| `src/recurring_sales_model/gui/streamlit/main_screen/subsection_out_metric_cards.py` | Unit economics and break-even metric cards. |
| `src/recurring_sales_model/gui/streamlit/main_screen/subsection_out_charts.py` | Altair chart construction from Pandas data. |
| `src/recurring_sales_model/gui/streamlit/utils_chart.py` and `utils_format.py` | Chart and control formatting helpers. |
| `src/recurring_sales_model/gui/streamlit/static/` | Existing favicon, icons and web manifest. The favicon is the asset declared as package data. |
| `tests/test_calculations.py` | Focused analytical tests. |

The top-level package is named `src`, and imports use `src.recurring_sales_model...`. Setuptools discovery in `pyproject.toml` explicitly includes `src*`; do not assume a conventional `recurring_sales_model` top-level namespace or change imports independently of an approved packaging change.

## Application and calculation boundaries

The main page calls `render_inputs()`, `calculate_monthly_results()`, `calculate_annual_results()` and the UI-level `calculate_break_even_analysis()`. Inputs/results are tuples and frozen dataclasses. UI modules transform records to Pandas DataFrames and construct Altair charts. `calculations.py` imports no Streamlit, Pandas or Altair and can be used directly with `ModelInputs`.

Read [architecture.md](architecture.md) for dependencies and [analytics-model.md](analytics-model.md) for equations and business rules. The functions for sustained and cumulative break-even exist in the calculation module and have tests, but the current UI does not invoke them.

## Tests and dependency checks

With the environment activated:

```powershell
python -m pytest -q
python -m pip check
```

The accepted hardening verification historically recorded 29 tests passing and no broken requirements. Those results were not rerun during documentation generation. The suite checks representative monthly/annual calculations, SG&A validation and break-even functions; it is not exhaustive proof of numerical or business correctness.

For a new analytical test, use synthetic inputs, derive expected values independently from the production function, and assert the relevant calculation contract and boundaries. Avoid using a production result to construct its own expected value.

## Extending the model

1. Identify whether a proposed change is a UI input/presentation change or changes financial behavior.
2. For calculation behavior, document the intended formula, period convention, units and boundary behavior before editing; obtain owner authorization for business-rule changes.
3. Add focused analytical tests with independently calculated expectations.
4. Keep input/result records and calculation functions independent of Streamlit where the existing structure permits.
5. Update [analytics-model.md](analytics-model.md), [architecture.md](architecture.md), [README.md](../README.md) and diagrams if the approved change affects their claims.
6. Run and report the checks that are authorized for the implementation change; do not imply a verification step was run when it was not.

Preserve existing defaults unless separately authorized. Do not silently introduce churn, expiration, ARR, cash collection or other new financial concepts. Values shown by the application are illustrative scenario assumptions and modeled outputs, not actual company results.

## Packaging and static assets

The favicon is resolved relative to `app.py` and is declared as package data for `src.recurring_sales_model` in `pyproject.toml`. The accepted wheel inspection found the favicon in the built wheel. Keep asset declarations narrow and retain the existing package namespace. Do not add binaries, generated diagrams, local configuration or unrelated static files to package data without approval.
