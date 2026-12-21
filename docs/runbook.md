# Local application runbook

## Scope and evidence labels

This runbook covers local development use of the Streamlit application. It does not describe production hosting or operations. **Historically verified** refers to the accepted application-hardening checks; **source-derived** means the command is supported by the project structure but was not run in that exact form. No application runtime or tests were executed during documentation generation.

## Prerequisites and installation

- Python 3.12 or later.
- Access to install the declared project dependencies in an isolated virtual environment.
- A browser for interactive local use.

From the repository root, the following setup is source-derived and has not been exercised as a fresh dependency installation:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

On macOS or Linux, use `source .venv/bin/activate` for activation. The application dependencies are declared in `pyproject.toml`; pytest is in the optional `dev` extra. No environment variables, secret files, external data files or database are required by the inspected source.

The accepted hardening work historically ran `python -m pip install --no-deps -e .` in the existing project environment, with its declared dependencies already present. It also built a wheel in an isolated build environment. A clean-environment dependency installation was not verified.

## Start and use the app

From the repository root with the environment active, the source-derived launch command is:

```powershell
python -m streamlit run src/recurring_sales_model/main/main.py
```

Streamlit normally prints a local URL (commonly `http://localhost:8501`). The exact default-port command above is source-derived. During hardening, the same entry point was started with Streamlit in headless mode on a dynamically selected loopback port; its health endpoint returned HTTP 200 and the server was stopped. Separate AppTest runs rendered the source, editable and extracted-wheel versions with zero app exceptions, including metrics, charts and tables. No browser-pixel review was performed.

The interface accepts forecast duration, sales start month, monthly new units, price per unit, COGS per unit and an SG&A profile. It presents monthly and annual financial outputs and break-even measures. Defaults are synthetic illustrative assumptions; outputs are scenario calculations, not actual company results.

## Stop

Stop the local Streamlit process with `Ctrl+C` in the terminal where it is running. No background server or production topology is configured by this repository.

## Basic verification

With the development environment active, run:

```powershell
python -m pytest -q
python -m pip check
```

Historically, the accepted hardening verification recorded 29 analytical tests passing and no broken requirements. It also checked application rendering via AppTest and a loopback server health endpoint. These historical results are not new Prompt 02 runs.

## Troubleshooting

- **Favicon does not appear:** `app.py` resolves `static/favicon.ico` relative to its module and passes it to Streamlit when present. If absent, page configuration receives no icon. For packaged use, confirm the favicon is included by the `src.recurring_sales_model` package-data rule. The accepted wheel inspection found it present.
- **`No module named src`:** run from the repository root or confirm the editable/wheel installation uses the `src*` package-discovery rule in `pyproject.toml`. The source convention imports `src.recurring_sales_model...`.
- **Streamlit command is unavailable:** after activating the project environment, use `python -m streamlit run ...` so Python uses the active environment.
- **Dependency issues:** inspect the active interpreter and declared dependencies, then use `python -m pip check`. Do not assume a clean install is verified by the historical test environment.
- **Invalid SG&A periods:** `calculate_monthly_results()` requires consecutive, non-overlapping SG&A periods covering the full forecast, with finite nonnegative monthly values. The interactive controls construct six-month intervals.

No recovery, production monitoring, backup, database, cloud deployment or CI/CD procedure is established by the repository.
