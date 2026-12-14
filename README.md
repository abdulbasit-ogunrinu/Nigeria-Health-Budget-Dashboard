# Nigeria's Health Budget Dashboard

A multi-page [Streamlit](https://streamlit.io) dashboard on public health financing in Nigeria. It tracks federal and state health allocations, releases and actual spending from **2015 to 2025**, breaks spending down by agency and programme, compares states, adjusts for inflation, and benchmarks Nigeria against African peers and the Abuja Declaration target.

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.50%2B-FF4B4B?logo=streamlit&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-5.24%2B-3F4F75?logo=plotly&logoColor=white)
![Tests](https://img.shields.io/badge/tests-26%20passing-brightgreen)
[![CI](https://github.com/abdulbasit-ogunrinu/Nigeria-Health-Budget-Dashboard/actions/workflows/ci.yml/badge.svg)](https://github.com/abdulbasit-ogunrinu/Nigeria-Health-Budget-Dashboard/actions/workflows/ci.yml)
![Data](https://img.shields.io/badge/data%20release-v1.0-C8922A)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://nigeria-health-budget-dashboard.streamlit.app/)

> **Live demo:** **[nigeria-health-budget-dashboard.streamlit.app](https://nigeria-health-budget-dashboard.streamlit.app/)**
>
> **Data release:** v1.0 · December 2026

---

## Table of contents

- [What this is](#what-this-is)
- [Problem statement](#problem-statement)
- [Aim and objectives](#aim-and-objectives)
- [Screenshots](#screenshots)
- [Questions this dashboard answers](#questions-this-dashboard-answers)
- [Pages](#pages)
- [Quick start](#quick-start)
- [Configuration](#configuration)
- [Project structure](#project-structure)
- [Data model](#data-model)
- [Data provenance](#data-provenance)
- [Methodology and analytical choices](#methodology-and-analytical-choices)
- [Indicator definitions](#indicator-definitions)
- [Reproducing the datasets](#reproducing-the-datasets)
- [Testing](#testing)
- [Deployment](#deployment)
- [Design and accessibility](#design-and-accessibility)
- [Performance](#performance)
- [Known limitations](#known-limitations)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [Licence and attribution](#licence-and-attribution)

---

## What this is

This dashboard answers a deceptively simple question: **where does Nigeria's public health money go, and is it enough?** It stitches together federal budget lines, state budgets, population, inflation and WHO health-financing benchmarks into a single interactive product.

The project is deliberately honest about data quality. Nigeria does not publish all budget data in one machine-readable place, so the repository separates three tiers of information — **published**, **derived** and **modelled** — and flags every row accordingly. Charts and tables are only as trustworthy as their source, and the app makes that visible rather than hiding it.

> **Research dataset, not an official statistical release.** Federal allocations and total budgets are anchored to published headline figures. Agency, programme, state, release and expenditure paths are modelled until source documents are transcribed. Population, CPI and WHO GHED benchmarks are official series. See [Data and methodology](views/methodology.py) before citing figures.

## Problem statement

Nigeria's public health financing is large, fragmented and hard to scrutinise. Federal and state budgets are published across appropriation acts, budget-office implementation reports, state budget documents, dashboards and PDFs, in inconsistent formats and with different definitions. In practice, this makes a set of basic accountability questions difficult to answer quickly:

- Is health being prioritised relative to the rest of government?
- Are approved allocations actually released and spent?
- Which agencies, programmes and states capture the money?
- How wide are the gaps between states and regions?
- How much of the apparent growth is real, and how much is inflation?
- How does Nigeria compare with its African peers and its own Abuja Declaration commitment?

Without a single, transparent view, budget conversations rely on headline figures and anecdote. Citizens cannot hold governments to account, researchers spend disproportionate time cleaning data, and policymakers lack a shared evidence base. This project addresses that evidence gap by assembling the available data into one reproducible dashboard, flagging what is published, derived or modelled, and exposing both the findings and the caveats.

## Aim and objectives

**Aim:** To make Nigeria's federal and state health spending transparent, comparable and easy to interrogate from 2015 to 2025, and to show whether observed changes represent real improvements in health financing or merely inflation and budget churn.

**Objectives:**

1. Consolidate federal and state health budget, release and expenditure data for 2015–2025 into a harmonised, machine-readable dataset.
2. Measure how health allocations have changed in nominal and real (CPI-deflated) terms, and how they compare with total government budgets and the 15% Abuja target.
3. Quantify the budget cycle — approval, release and actual spending — and the execution gap by year and economic class.
4. Identify which MDAs and programmes receive federal health spending, and measure concentration over time.
5. Compare health spending per person across the 36 states and the FCT, and across geopolitical zones.
6. Benchmark Nigeria against 46 African peers and WHO GHED indicators, including out-of-pocket spending.
7. Document data provenance, methods, formulas and limitations, and run automated integrity checks so results are auditable and reproducible.
8. Deliver the analysis as an interactive, accessible, open and tested codebase.

## Screenshots

| Overview | States and spending |
| --- | --- |
| ![Overview](docs/screenshots/overview.jpeg) | ![States and spending](docs/screenshots/states.jpeg) |
| **International comparison** | **Data and methodology** |
| ![International comparison](docs/screenshots/benchmarks.jpeg) | ![Data and methodology](docs/screenshots/methodology.jpeg) |

## Questions this dashboard answers

Each question maps to a page in the app, and each answer reflects the current data release (v1.0).

**1. How has the federal health budget changed over time?**
The federal health allocation rose from **₦237.0bn in 2015** to **₦2.48trn in 2025** — about **10.5×** in nominal terms, a **26.5% compound annual growth rate**. Because consumer prices rose about **5.4×** over the same period, the gain in constant 2025 naira is **1.93×** (a **6.8% real CAGR**). Real federal spending per person grew **1.84×**, from about **₦4,823** to **₦8,850** in 2025 naira.
*Explore:* **Federal allocations** and **Real spending**.

**2. What share of the federal budget goes to health?**
Health has **never reached 15%** of the federal budget in this series. The share was **4.5% in 2025**, having peaked at **5.5% in 2024** and fallen to a low of **3.5% in 2019** — in every year well below the Abuja Declaration target.
*Explore:* **Federal allocations**.

**3. How much of the approved budget is released and spent?**
In 2025, **93.0%** of the approved health budget was released and **84.8%** was actually spent, leaving an execution gap of **₦377.8bn (15.2%)**. Execution varies by economic class: **capital 77.9%**, overhead **89.8%** and personnel **91.3%** — capital projects are consistently the weakest.
*Explore:* **Budget execution**.

**4. Which MDAs and programmes receive the money?**
Spending is moderately concentrated: the **top five MDAs account for about 69%** of federal health spending (Herfindahl–Hirschman Index of **1,171**). In 2025 the largest recipients by actual spending were **Teaching Hospitals (₦364.9bn)**, the **National Primary Health Care Development Agency (₦304.6bn)**, the **Basic Health Care Provision Fund (₦279.4bn)**, **Federal Medical Centres (₦252.7bn)** and the **Federal Ministry of Health & Social Welfare (₦249.4bn)**. By programme, **tertiary hospital services (₦708.3bn)** and **primary health care (₦476.1bn)** dominate, followed by health insurance, policy and coordination, and immunisation.
*Explore:* **Agencies and programmes**.

**5. How does spending per person vary across states?**
Very widely. In 2025, aggregate state health spending averaged **₦6,484 per person**, but the spread was **7.3×**: **Lagos spent ₦22,214** per person while **Taraba spent ₦3,037**. Other high spenders include the **FCT (₦11,070)** and **Akwa Ibom (₦10,407)**; other low spenders include **Yobe (₦3,283)** and **Zamfara (₦3,298)**.
*Explore:* **States and spending**.

**6. How do state and federal patterns compare?**
States and the FCT approved **₦1.94trn** for health in 2025 and spent **₦1.54trn**. Aggregate state spending per person (**₦6,484**) is **0.73×** the federal figure (**₦8,850**). State spending was **42.3%** of the combined state + federal actual spending shown. The two series overlap through federal transfers, so they are **not consolidated** and should not be added without adjusting for double counting.
*Explore:* **Overview** and **States and spending**.

**7. How much of the growth is real after inflation?**
Most of the headline growth is price growth. Nominal federal allocation rose **10.5×** between 2015 and 2025, but in constant 2025 naira it rose **1.93×** — a nominal CAGR of **26.5%** versus a real CAGR of **6.8%**. Consumer prices rose about **5.4×** over the period.
*Explore:* **Real spending**.

**8. How does Nigeria compare with peers and the Abuja target?**
In 2023, WHO GHED data puts Nigeria at **4.3% of general government expenditure on health** — **10.7 percentage points below** the 15% Abuja target, and below the **46-country median of 6.4%** (8th lowest of 46). Government health spending was **US$9.6 per person**, less than half the peer median of **US$21.5** (12th lowest). Households paid **71.9%** of current health spending out of pocket — **the highest share in the 46-country set**, against a peer median of **32.4%**.
*Explore:* **International comparison**.

> **Why these caveats matter:** state, MDA/programme and release/expenditure splits are modelled; federal totals, population, CPI and GHED are anchored to published series. Read each answer as a well-documented estimate, not an audited figure. See [Data and methodology](views/methodology.py).

## Pages

| Page | Question it answers | What it contains |
| --- | --- | --- |
| **Overview** | What is happening to health spending overall? | Headline KPI cards, approved-vs-spent trend, execution scorecard, health share of the federal budget, federal/state per-person comparison. |
| **Federal allocations** | How has the federal health budget changed, and what share of government is it? | Nominal and real envelope, year-on-year growth, federal vs state totals, health-share trend against the Abuja target, annual table. |
| **Budget execution** | How much of the approved budget is released and actually spent? | Approval → release → expenditure funnel, execution/utilisation rates, the execution gap, capital vs recurrent spending, annual scorecard with red/amber/green flags. |
| **Agencies and programmes** | Which MDAs and programmes receive the money? | Agency treemap, largest agencies, concentration over time (top-five share and HHI), economic-class composition, agency scorecard, programme ranking. |
| **States and spending** | How does spending per person vary across states? | State choropleth, top/bottom rankings, priority-vs-spending scatter, geopolitical-zone averages, state health shares, federal/state comparison, searchable state scorecard. |
| **Real spending** | How much of the growth is real after inflation? | CPI deflation to the latest base year, nominal vs real spending, annual inflation, real spending per person, real-value table. |
| **International comparison** | How does Nigeria compare with peers and the Abuja target? | GHED peer bars (GGE share and spend per person), Abuja 15% target, out-of-pocket share, peer-median trend, comparison table. |
| **Data and methodology** | Where does the data come from and how is it calculated? | Official/derived/modelled breakdown, sources, harmonised schema, indicator formulas, data hierarchy, limitations, production checklist, automated integrity checks, CSV downloads. |

## Quick start

**Requires Python 3.11+.**

```bash
# 1. Clone and enter the project
git clone <your-repo-url>
cd "Nigeria's Health Budget Dashboard"

# 2. Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
streamlit run app.py
```

The processed data is committed, so **the dashboard needs no data downloads or API keys at runtime**. The only external request is the Montserrat webfont from Google Fonts, which falls back to a system sans-serif when offline. Streamlit opens `http://localhost:8501` by default.

To run on a specific port:

```bash
streamlit run app.py --server.port 8505
```

## Configuration

The app reads its theme and server defaults from `.streamlit/config.toml`:

```toml
[theme]
base = "light"
primaryColor = "#0B6E4F"
backgroundColor = "#F7F7F2"
secondaryBackgroundColor = "#EDF1E8"
textColor = "#182620"
font = "Montserrat:https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700&display=swap"

[server]
headless = true
runOnSave = true

[browser]
gatherUsageStats = false

[client]
toolbarMode = "minimal"
```

- **Theme:** forest green, brass and warm paper, with Montserrat throughout. The same palette and font are mirrored in `src/config.py` and `src/ui.py` so charts and native widgets stay consistent.
- **Navigation:** `app.py` uses `st.navigation` with two groups — *Analysis* (seven pages) and *Reference* (methodology). Each page has its own URL path.
- **Year filter:** most pages share a sidebar year-range control (`ui.year_filter`), so the whole dashboard can be scoped to a period.

## Project structure

```
.
├── app.py                     # Streamlit entry point and navigation
├── requirements.txt
├── pytest.ini                 # Scopes test discovery to tests/
├── LICENSE                    # MIT license (code)
├── .streamlit/config.toml     # Theme and server settings
├── src/
│   ├── config.py              # Paths, colour palette, zones, Abuja target, data version
│   ├── data.py                # Cached loaders, joins and derived tables
│   ├── metrics.py             # Pure, unit-tested indicator functions
│   ├── charts.py              # Plotly chart builders
│   └── ui.py                  # CSS, layout helpers, KPI/table/notice components
├── views/                     # One module per dashboard page
│   ├── overview.py
│   ├── allocation.py
│   ├── execution.py
│   ├── distribution.py
│   ├── states.py
│   ├── real_value.py
│   ├── benchmarks.py
│   └── methodology.py
├── scripts/
│   ├── fetch_worldbank.py     # Official CPI, population, GHED series and state map
│   └── build_budget_data.py   # Calibrated federal + state budget dataset
├── data/
│   ├── raw/                   # GeoJSON state boundaries, World Bank API cache
│   └── processed/             # CSVs the app reads (committed for reproducibility)
├── tests/
│   ├── test_data.py           # Dataset coverage and accounting identities
│   └── test_metrics.py        # Indicator maths
├── .github/workflows/ci.yml   # Tests + import check on push and pull request
└── docs/
    └── screenshots/           # README images
```

## Data model

All monetary columns are stored in **absolute naira** (not billions). Charts format values compactly into ₦bn/₦trn; tables often show billions for readability.

### Processed datasets

| File | Rows | Coverage | Status | Used for |
| --- | ---: | --- | --- | --- |
| `federal_health_budget.csv` | 627 | 2015–2025 | `published_aggregate` (totals anchored; split modelled) | Federal trend, execution, agency/programme analysis |
| `state_health_budget.csv` | 407 | 2015–2025, 37 states + FCT | `modelled` | State comparisons, choropleth, zone averages |
| `government_budgets.csv` | 418 | 2015–2025, federal and state | Federal published; state modelled | Total budgets and health-share denominators |
| `population.csv` | 433 | 2000–2025, Nigeria + 37 states | Official national; derived state | Per-capita calculations |
| `cpi_nigeria.csv` | 26 | 2000–2025 | Official (NBS / World Bank) | Real-value deflation |
| `ghed_africa.csv` | 10,883 | 2000–2025, 46 countries, 10 indicators | Official (WHO GHED via World Bank) | International benchmarking; headline ratios complete to 2023 |
| `country_meta.csv` | 46 | — | Reference | Country names, regions, peer flag |
| `population_nigeria.csv` | 26 | 2000–2025 | Official (World Bank) | Input to the budget build script |

### Core budget schema (federal and state)

| Column | Type | Description |
| --- | --- | --- |
| `year` | int | Budget year (2015–2025) |
| `government_level` | str | `Federal` or `State` |
| `state` | str | `Nigeria` for federal rows; state name otherwise |
| `zone` | str | Geopolitical zone (state file only) |
| `mda` | str | Ministry, department or agency |
| `programme` | str | Programme or line item |
| `economic_class` | str | `Personnel`, `Overhead` or `Capital` |
| `approved_budget` | float | Original approved allocation (₦) |
| `revised_budget` | float | Revised allocation (₦) |
| `amount_released` | float | Amount released (₦) |
| `actual_expenditure` | float | Actual expenditure (₦) |
| `source` | str | Source attribution |
| `data_status` | str | `published_aggregate` / `modelled` / `official` |
| `notes` | str | Free-text caveat for the row |

### GHED long format (`ghed_africa.csv`)

| Column | Description |
| --- | --- |
| `iso3` | ISO-3 country code |
| `country` | Country name |
| `year` | Calendar year |
| `indicator_code` | World Bank indicator ID (e.g. `SH.XPD.GHED.GE.ZS`) |
| `indicator` | Human-readable indicator label |
| `value` | Indicator value |
| `source` | `World Bank WDI / WHO GHED` |

`src/data.py` pivots this long table into short analysis names (`gghe_gge`, `gghe_pc_usd`, `oop_che`, …) via `GHED_SHORT_NAMES`.

### Replacing the data

Every budget row carries `data_status` and `notes`. To move from seed data to an auditable release, replace the CSVs in `data/processed/` with transcribed source data — **the dashboard updates without code changes**, as long as the column schema is preserved. Clear the Streamlit cache (press `C` in the app) or restart the server afterwards.

## Data provenance

This dashboard uses a **calibrated seed dataset** for budget line items. It is not an official statistical release.

| Dataset | Status | Notes |
| --- | --- | --- |
| Federal health allocations and total federal budgets, 2015–2025 | Published anchors | Aligned to headline appropriation figures; 2025 = ₦2.48trn / 4.5% share / 84.8% execution. |
| Federal MDA, programme and economic-class split | Modelled | Calibrated until appropriation line items are transcribed. |
| Federal release and expenditure paths | Modelled | Calibrated to reported execution behaviour; replace with Budget Office implementation reports. |
| State budgets, releases and expenditure, 36 states + FCT | Modelled | Calibrated to state size, zone and priority patterns; replace with NGF / audited statements. |
| Population | Official national, derived state | World Bank national totals; state shares derived from NBS projections. |
| Consumer price index | Official | World Bank WDI (NBS CPI), 2000–2025. |
| WHO GHED indicators | Official | 46 African countries, 2000–2025, latest complete year for headline ratios 2023. |
| State boundaries | Official | geoBoundaries ADM1, CC BY 4.0. |

## Methodology and analytical choices

- **Percentages are percentage points (0–100), not fractions.** A health share of `4.5` means 4.5%.
- **Per-capita spending** is actual expenditure divided by population in the same year.
- **Real values** are nominal amounts deflated to the most recent year with a CPI observation, which is also the base year shown in the UI.
- **Federal and state series are not consolidated.** Federal transfers to states can appear in both series, so adding them would double-count. The app shows them side by side and labels the overlap.
- **State aggregates** are direct sums of the 37 state + FCT rows; the state aggregate is verified to equal the sum of states in the test suite.
- **Health share** uses total government budget (federal or state) as the denominator, matching the Abuja Declaration's definition of total government expenditure.
- **GHED boundaries differ from Nigeria's budget accounts.** GHED covers all levels of government and uses an international health-accounts definition, so it is used for international benchmarking, not to recompute the naira budget.
- **Concentration** is measured with the top-five spending share and the Herfindahl–Hirschman Index (0 = dispersed, 10,000 = one recipient).
- **Data hierarchy:** when series conflict, published official series win over derived series, which win over modelled values. The methodology page documents this hierarchy.

## Indicator definitions

Rates are in percentage points (0–100).

| Indicator | Formula |
| --- | --- |
| Health budget share | `approved health budget ÷ total approved budget × 100` |
| Release rate | `amount released ÷ approved health budget × 100` |
| Execution rate | `actual health expenditure ÷ approved health budget × 100` |
| Utilisation rate | `actual health expenditure ÷ amount released × 100` |
| Execution gap | `approved health budget − actual health expenditure` |
| Per-capita spending | `actual health expenditure ÷ population` |
| Real value | `nominal × CPI(base year) ÷ CPI(year)` |
| Year-on-year growth | `(value_t ÷ value_{t−1} − 1) × 100` |
| CAGR | `((end ÷ start)^(1 ÷ periods) − 1) × 100` |
| Capital share | `capital expenditure ÷ total health expenditure × 100` |
| Top-five share | `sum of five largest values ÷ sum of all positive values × 100` |
| MDA concentration (HHI) | `Σ (spending share of recipient)² × 10,000` |

All indicator functions live in `src/metrics.py` and are pure and unit-tested. Ratios return `NaN` rather than raising when a denominator is zero or missing.

## Reproducing the datasets

The committed processed data is enough to run the app. To refresh the official series and rebuild the calibrated budget dataset:

```bash
python scripts/fetch_worldbank.py    # CPI, population, GHED series, country metadata, state GeoJSON
python scripts/build_budget_data.py  # calibrated federal and state budget dataset
python -m pytest -q                  # integrity and indicator tests
```

- `fetch_worldbank.py` caches raw API responses in `data/raw/worldbank/`, so the pipeline can be re-run offline after the first successful download.
- `build_budget_data.py` uses a fixed random seed, so the modelled split is reproducible.
- The build script expects `population_nigeria.csv`, which is produced by the fetch script.

## Testing

```bash
python -m pytest -q
```

The suite has **26 tests** in two modules (test discovery is scoped to `tests/` by `pytest.ini`, so local scratch files are never collected):

- **`tests/test_data.py`** — required files exist; federal/state schemas; budget-cycle identities (`actual ≤ released ≤ approved`); one total budget per state-year; population completeness; federal anchor values and health shares; real-metric consistency; state aggregate equals the sum of states; distribution totals match annual totals; GHED values are plausible; the GeoJSON covers every state; and all integrity checks pass.
- **`tests/test_metrics.py`** — safe division, percentage-point execution metrics, input immutability, health share, per-capita handling of missing population, CPI deflation, CAGR, top-five share and HHI, weighted mean, year-on-year growth, and percentage formatting.

The same integrity checks are surfaced to users on the **Data and methodology** page, so a data regression is visible in the product, not just in CI.

CI runs on every push to `main` and on every pull request (`.github/workflows/ci.yml`): it installs `requirements.txt`, checks that the app modules import cleanly, and runs the suite on Python 3.11 and 3.12.

## Deployment

### Streamlit Community Cloud (recommended)

1. Push this repository to GitHub.
2. Sign in at [share.streamlit.io](https://share.streamlit.io) with GitHub.
3. Choose **New app**, select the repository and branch, and set the main file to `app.py`.
4. Deploy. Dependencies install automatically from `requirements.txt`.

No secrets or environment variables are needed: the processed data is bundled, so there are no API calls to configure. The only external request is the Montserrat webfont, which degrades gracefully to a system font if unavailable. The live app is at **<https://nigeria-health-budget-dashboard.streamlit.app/>**; after re-deploying under a different subdomain, update the link at the top of this README.

### Docker (optional)

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

```bash
docker build -t nigeria-health-budget .
docker run -p 8501:8501 nigeria-health-budget
```

## Design and accessibility

- **Typography:** Montserrat is applied in both the Streamlit theme and every Plotly chart, so native widgets and figures share one typeface.
- **Palette:** deep forest green, brass/gold and warm paper, with zone-specific colours for maps and comparisons. Defined once in `src/config.py`.
- **Motion:** subtle CSS-only fade-in and hover transitions. A `prefers-reduced-motion` media query disables animation for users who ask for it.
- **Responsive layout:** KPI cards reflow 4 → 3 → 2 → 1 columns as the viewport narrows, and grids placed inside narrow `st.columns` accept an explicit column count so values never wrap mid-number.
- **Accessibility:** semantic headings, colour contrast chosen for the warm background, tabular figures for numbers, and no reliance on colour alone to convey execution status (labels accompany red/amber/green flags).

## Performance

- Every loader and derived table in `src/data.py` is wrapped in `@st.cache_data`, so page navigation and year-filter changes are instant after the first load.
- The largest file (`ghed_africa.csv`, ~10.9k rows) is pivoted once and cached.
- No data-API calls at runtime, so there is no API latency or failure mode in the deployed app. The Montserrat webfont is the only external request and has a system-font fallback.

## Known limitations

1. MDA, programme and economic-class splits are modelled until appropriation line items are transcribed.
2. Federal, state and WHO health-account boundaries differ; GHED covers all levels of government.
3. No consolidated government total is computed because federal transfers to states can appear in both series.
4. State population is derived; small per-capita differences should be treated with caution.
5. The all-items CPI is not a health-specific deflator.
6. GHED values are annual WHO estimates and may be revised.
7. Supplementary budgets and revised appropriations are not fully captured.
8. The seed dataset is designed for analysis and demonstration, not for audit or legal use.

## Roadmap

- [ ] Transcribe federal MDA and programme appropriation line items.
- [ ] Replace modelled state data with NGF / audited statements.
- [ ] Add quarterly budget-vs-actual tracking.
- [ ] Add per-chart CSV/PNG export.
- [ ] Add a health-specific deflator.
- [x] Run `pytest` on every push with GitHub Actions CI.
- [x] Declare an open-source licence (MIT).

## Contributing

1. Create a branch and make changes.
2. Keep indicator logic in `src/metrics.py` pure, and add or update tests for any new metric.
3. Run `python -m pytest -q` before opening a pull request.
4. If you change the data schema, update [Data model](#data-model), the methodology page and the tests together.
5. For data refreshes, prefer replacing files in `data/processed/` over editing loaders.

Code style follows the existing modules: type hints, `from __future__ import annotations`, `snake_case`, and small single-purpose functions.

## Licence and attribution

**Code:** released under the [MIT License](LICENSE) © 2026 Abdulbasit Ogunrinu. You may use, modify and distribute the code with attribution.

**Data:** budget line items in this repository are a calibrated research dataset and must not be presented as official statistics. Population, CPI and health-financing indicators are from the World Bank and WHO GHED. State boundaries are from geoBoundaries (CC BY 4.0).

If you use the dashboard or its data in a report, cite it as:

> *Nigeria's Health Budget Dashboard* (v1.0, December 2026). Federal and state health budget analysis; source data from the Budget Office of the Federation, BudgIT, the World Bank, WHO GHED and geoBoundaries.

---

Built with Streamlit, Plotly and pandas.
