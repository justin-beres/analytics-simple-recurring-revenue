# Repository audit and documentation record

**Record date:** 2026-12-21

**Purpose:** Preserve the source-based Prompt 01 findings and record subsequent owner decisions and hardening resolutions without rewriting the original baseline.

**Current repository:** `analytics-simple-recurring-revenue` — `https://github.com/justin-beres/analytics-simple-recurring-revenue`

**Local checkout:** the owner’s local checkout of this repository; its host-specific absolute path is omitted from this public record.

**Documentation-generation baseline:** branch `main`, HEAD `cbcd31228438c7650f685b52a9fb0106ceda9052` (`fix: improve application portability and verify financial calculations`), one commit ahead and zero behind local `origin/main`, clean worktree and empty index before this documentation scope.

**Toolkit reference:** Repository Documentation Toolkit at `25c8965cf8514da294a73f0f598b418f920ca5c8`, branch `main`.
**Profile and scope:** Profile 2, explicitly approved; seven Markdown files and two PlantUML/SVG pairs.

## Method and boundaries

The original audit at `07beba545d1bbec42c1093292a5be57e264f66d1` used static inspection of tracked source, `pyproject.toml`, assets, tests and repository state. It did not execute the application, analytical simulations, tests or package builds. The subsequent hardening engagement was owner-authorized and introduced a portable favicon path, package discovery/data configuration and focused tests. Its accepted historical verification evidence is summarized below; Prompt 02 did not rerun tests, build packages or launch the application.

Material implementation references include [`app.py`](../src/recurring_sales_model/gui/streamlit/app.py), [`main.py`](../src/recurring_sales_model/main/main.py), [`main_page_renderer.py`](../src/recurring_sales_model/gui/streamlit/main_screen/main_page_renderer.py), [`models.py`](../src/recurring_sales_model/application/use_cases/models.py), [`calculations.py`](../src/recurring_sales_model/application/use_cases/calculations.py), input and output modules under `src/recurring_sales_model/gui/streamlit/main_screen/`, [`pyproject.toml`](../pyproject.toml), and [`test_calculations.py`](../tests/test_calculations.py).

This public record avoids host-specific filesystem values and contains no credentials or customer data. A path/content review is not proof that all possible disclosure risks are absent. Git history was not independently audited for historical disclosures.

## Original Prompt 01 findings

These findings describe the original audit snapshot at `07beba545d1bbec42c1093292a5be57e264f66d1`, not the current post-hardening implementation.

| Original finding at audit time | Later status (2026-12-21) | Evidence and remaining limit |
|---|---|---|
| `app.py` used a machine-specific favicon path. | **Resolved** | The accepted hardening commit resolves `static/favicon.ico` relative to `__file__`; source, editable and extracted-wheel AppTest checks passed historically. The personal path is not reproduced here. |
| `app.py` imported Pillow although it was not directly declared. | **Resolved** | The app-level import was removed; Streamlit receives the existing favicon path. Active application imports align with declared runtime dependencies. Pillow may remain in an environment transitively, but it is not required directly by this app code. |
| Favicon package inclusion was unverified. | **Resolved** | `pyproject.toml` includes the favicon as package data. Historical wheel inspection found it in the built wheel; extracted-wheel AppTest resolved it. |
| No analytical test cases existed. | **Resolved** | `tests/test_calculations.py` added focused tests for monthly and annual behavior, SG&A validation and break-even functions. Historical result: 29 passed, zero failures or skips. This is not exhaustive correctness proof. |
| Runtime portability and page behavior were unverified. | **Partially resolved** | Historical source, editable and extracted-wheel AppTest runs had zero app exceptions and rendered metrics, charts and tables. A loopback server health endpoint returned HTTP 200 and the process was stopped. Browser-pixel appearance was not verified. |
| Engineering documentation was absent. | **Resolved** | This approved Profile 2 set supplies the README, durable agent instructions, architecture, model, developer, runbook and audit documentation, plus two diagrams. |
| No repository license was established. | **Deferred** | The owner explicitly deferred licensing. No license file or license metadata was added. Public visibility does not establish reuse permission. |
| The expected PlantUML tool path was initially unavailable in the audit environment. | **Resolved** | The later hardening check found the owner-profile JAR with matching checksum and PlantUML 1.2026.10. A separate Graphviz version discrepancy remains outstanding (see below). |
| Provenance of financial defaults was unconfirmed. | **Resolved** | The owner confirmed the defaults are synthetic illustrative values suitable for public disclosure. They remain unchanged and are not actual company results. |

## Application and model summary

The application is a modular Streamlit financial model using functional decomposition and frozen dataclass records. It accumulates active units from a configured sales start month, calculates monthly sales, COGS, gross profit, SG&A and EBITDA, aggregates financial-period totals into model years, and presents selected volume and time break-even results. It has no churn, expiration, cash-collection, ARR or customer lifetime calculation. The calculations can be called independently of Streamlit.

Dependencies declared in `pyproject.toml` are Streamlit, Pandas and Altair (`>=6.4.0,<7.0`); pytest is an optional development dependency. Python `>=3.12` is declared. There is no configured database, external business data integration or production deployment topology.

## Accepted hardening verification evidence

The accepted Prompt 01A/01B record reports the following historical checks:

- `python -m pytest -q`: 29 passed, zero failed, zero skipped; no pytest warnings.
- `python -m pip check`: no broken requirements.
- Streamlit AppTest from source checkout, editable install and extracted wheel: zero app exceptions in each; title, metrics, three charts and two tables were observed.
- Built wheel inspection: the favicon was included.
- A local loopback Streamlit server returned HTTP 200 from its health endpoint and was stopped.
- `calculations.py`, `models.py`, financial defaults and application version were preserved.

These are accepted historical results, not Prompt 02 execution. Prompt 02 did not run tests, a build or the app.

## Documentation and diagram verification context

The approved deliverables are new files; no prior target documentation was overwritten. Diagram generation used the local owner-profile PlantUML installation. The JAR checksum matched the owner profile. PlantUML’s diagnostic reports Graphviz 2.44.1 while shell-resolved `dot` reports 13.1.2; the executable PlantUML used was not established. The owner accepted this as a nonblocking toolchain limitation subject to successful local syntax, rendering, semantic, SVG integrity and visual checks. Diagram checks are reported in the Prompt 02 completion report.

## Outstanding decisions and limitations

- Licensing remains **Deferred** by the owner.
- Existing image asset ownership and redistribution rights remain **Unknown** and were not independently established.
- Browser-pixel rendering and visual appearance remain unverified; historical AppTest evidence is not a browser visual review.
- Numerical correctness beyond the focused tests remains unestablished.
- PlantUML’s internally reported Graphviz version differs from the shell version; the exact executable used by PlantUML remains unknown.
- Historical Git disclosure implications were not independently assessed.

The owner’s Gate 2 acceptance of the generated documentation remains pending. Gate 2 does not authorize staging or commit; Gate 3 authorization is separate.
