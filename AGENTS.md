# Repository instructions for AI-assisted development

## Purpose and boundaries

This repository contains `recurring-sales-model`, a Python 3.12+ Streamlit application for illustrative recurring unit sales and operating-performance scenarios. Work only within the repository and the scope the owner authorizes. Do not infer permission to stage, commit, publish, install packages, access external systems, or change application behavior from these instructions.

## Application structure

- `src/recurring_sales_model/main/main.py` is the Streamlit command entry point.
- `src/recurring_sales_model/gui/streamlit/` contains the app setup, input controls, result presentation, charts and formatting helpers.
- `src/recurring_sales_model/application/use_cases/models.py` defines frozen input and result dataclasses.
- `src/recurring_sales_model/application/use_cases/calculations.py` contains analytical calculations and SG&A validation.
- Imports use the existing `src.recurring_sales_model...` namespace. Preserve that package convention unless the owner separately approves a packaging or architecture change.
- `pyproject.toml` declares dependencies, package discovery and the favicon package-data rule.

The calculation functions do not depend on Streamlit. Preserve the distinction between input collection, analytical calculations and presentation transformations. Do not treat empty `infrastructure` or `interface_adapters` packages as implemented services or layers.

## Financial model integrity

- Treat financial formulas and time-period conventions as business behavior. Do not silently change them or add churn, expiration, ARR, cash collection, customer lifetime value or other unapproved functionality.
- Before changing a formula or rule, identify the current implementation, affected outputs and expected business behavior, then obtain explicit owner authorization.
- Analytical tests must use synthetic inputs and independently calculated expected values. Do not derive expected values by calling the production calculation under test.
- Add or update focused tests for changes to calculation behavior, including relevant boundaries and validation.
- Preserve current default inputs. They are synthetic illustrative assumptions, not actual company financial information. Do not present modeled outputs as actual business results.

## Development and verification

Use Python 3.12 or later and the project virtual environment. Declare any new direct runtime dependency in `pyproject.toml`; do not rely on an undeclared transitive import. The optional `dev` extra includes pytest.

From the repository root, the usual verification commands are:

```powershell
python -m pytest -q
python -m pip check
```

Report what was actually run and its environment. Do not claim that tests, startup, package installation or a browser check passed when they were not performed.

## Public data and confidentiality

Use synthetic examples in tests and documentation. Never add credentials, private configuration, personal filesystem paths, customer information, proprietary financial information or real business results. Existing default assumptions have owner-confirmed illustrative provenance; that confirmation does not authorize adding unrelated real financial data.

## Documentation and diagrams

Update applicable documentation when approved implementation work changes inputs, formulas, outputs, architecture, dependencies, packaging, startup or verification. Keep material claims tied to source evidence and distinguish static-derived instructions from verified execution.

For an approved diagram change, keep the readable PlantUML source beside its SVG. Do not add remote includes or assets. Report syntax, rendering, SVG integrity, semantics and visual review separately; a successful render alone does not establish readability.

## Git and authorization

Preserve all existing owner work. Stage only exact paths explicitly approved for staging. Do not stage broadly. Obtain explicit authorization for staging and local commits; remote operations require separate authorization. Do not modify Git configuration or rewrite history without explicit approval.
