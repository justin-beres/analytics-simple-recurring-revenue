# Recurring Sales Financial Model

An interactive Python and Streamlit financial modeling application for exploring monthly unit sales, recurring sales revenue, gross profit, SG&A, EBITDA, annual financial summaries, and break-even scenarios under configurable illustrative assumptions.

The project is named `analytics-simple-recurring-revenue` in Git and `recurring-sales-model` in package metadata. Its current application version is `0.1.0`.

## What it models

Users choose a forecast duration, sales start month, new units per month, sales price and cost per unit, and monthly SG&A periods. The model accumulates active units after the sales start month and calculates monthly sales, COGS, gross profit and EBITDA. It groups monthly results into model years and presents financial metrics, charts, an annual income statement and a monthly detail table.

The defaults are synthetic illustrative assumptions. User-entered scenarios and calculated outputs are model results, not actual company financial results. The application does not model churn, unit expiration, cash collections, ARR or customer lifetime value.

## Technology

- Python 3.12 or later
- Streamlit for the interactive interface
- Pandas for result tables and chart data transformations
- Altair for charts
- Python dataclasses for model inputs and results
- pytest for analytical unit tests

Runtime dependencies are declared in [`pyproject.toml`](pyproject.toml). Altair is constrained to `>=6.4.0,<7.0`; Streamlit and Pandas are declared without version bounds.

## Application flow

The Streamlit interface collects inputs, calls the analytical functions, then presents commercial metrics, reference-month volume break-even, first and sustained monthly EBITDA break-even, and monthly active units against the SG&A-dependent break-even requirement. Calculation functions and immutable input/result records are separate modules and can be invoked without the UI.

![UML component diagram for the application modules and their dependencies](docs/diagrams/components.svg)

The [architecture guide](docs/architecture.md) describes components and dependencies. The [analytics model](docs/analytics-model.md) documents formulas and business conventions.

## Local setup and launch

Prerequisites: Python 3.12 or later and a working Python package installer. The following fresh-environment setup is source-derived; a clean environment dependency installation was not performed during the accepted hardening verification.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m streamlit run src/recurring_sales_model/main/main.py
```

On macOS or Linux, activate the environment with `source .venv/bin/activate`. Streamlit prints the local URL when it starts. The run command is based on the existing entry point. During application hardening, Streamlit AppTest rendered the source, editable and extracted-wheel applications without application exceptions; a loopback-only Streamlit server returned HTTP 200 from its health endpoint. A clean-environment install and browser-pixel visual check were not part of that verification. See the [runbook](docs/runbook.md) for evidence labels and troubleshooting.

## Tests

From the repository root with the development dependencies installed:

```powershell
python -m pytest -q
python -m pip check
```

The accepted hardening verification recorded 29 analytical tests passing and `pip check` reporting no broken requirements. The current enhanced suite contains 40 analytical tests and passed during implementation verification.

## Documentation

- [Architecture](docs/architecture.md)
- [Analytics model](docs/analytics-model.md)
- [Developer guide](docs/developer-guide.md)
- [Runbook](docs/runbook.md)
- [Repository audit](docs/repository-audit.md)
- [Repository-specific AI instructions](AGENTS.md)
- [Component diagram source](docs/diagrams/components.puml) and [rendered SVG](docs/diagrams/components.svg)
- [Analytical workflow source](docs/diagrams/analytics-workflow-activity.puml) and [rendered SVG](docs/diagrams/analytics-workflow-activity.svg)

## Licensing

This repository is public, but no license has been established. Public visibility does not itself grant permission to reuse the source. Licensing implementation is deferred by the owner. Ownership and redistribution rights for existing image assets have not been independently established.
