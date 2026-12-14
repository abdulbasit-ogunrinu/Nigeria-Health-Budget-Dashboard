"""Data and methodology: provenance, definitions, limitations and downloads."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src import config, data, ui


SOURCES = [
    {
        "Source": "BudgIT",
        "Series": "Federal and state health allocations; MDA and programme budgets",
        "Coverage": "2015–2025",
        "Use in dashboard": "Federal health envelope anchors; MDA/programme structure; state benchmarks",
        "Link": "https://budgit.org/",
    },
    {
        "Source": "NGF Public Finance Database",
        "Series": "State budgets, actual expenditure, budget performance",
        "Coverage": "State fiscal years",
        "Use in dashboard": "State total budgets and execution comparison",
        "Link": "https://publicfinance.ngf.org.ng/",
    },
    {
        "Source": "WHO GHED",
        "Series": "GGHE-D, OOP, current health expenditure, per-capita spending",
        "Coverage": "2000–2023",
        "Use in dashboard": "International benchmarks and Abuja target test",
        "Link": "https://apps.who.int/nha/database",
    },
    {
        "Source": "World Bank WDI",
        "Series": "Population, CPI, GHED mirror indicators",
        "Coverage": "2000–2025",
        "Use in dashboard": "Per-capita denominators, inflation adjustment, peer data",
        "Link": "https://databank.worldbank.org/source/world-development-indicators",
    },
    {
        "Source": "NBS",
        "Series": "Consumer Price Index; state population projections",
        "Coverage": "2015–2025",
        "Use in dashboard": "Real values; state population shares",
        "Link": "https://www.nigerianstat.gov.ng/",
    },
]


def render() -> None:
    ui.page_header(
        title="Data and methodology",
        subtitle=(
            "Sources, data status, indicator definitions, limitations, and downloads."
        ),
    )

    ui.notice(
        "Federal health allocations and total federal budgets are anchored to published headline figures. "
        "MDA, programme and economic-class splits, release and expenditure paths, and state-level series are modelled. "
        "Population, CPI and WHO GHED indicators are official series from the World Bank. "
        "Replace the processed CSV files with transcribed source data and the dashboard will update."
    )

    ui.section("What is official, derived and modelled", "Every dataset carries a status flag.")
    quality = data.data_quality_summary()
    st.dataframe(
        quality,
        width="stretch",
        hide_index=True,
        column_config={"Rows": st.column_config.NumberColumn(format="%d")},
    )

    ui.section("Sources", "Primary sources recommended for a production release.")
    st.dataframe(
        pd.DataFrame(SOURCES)[["Source", "Series", "Coverage"]],
        width="stretch",
        hide_index=True,
    )
    st.markdown(
        "\n".join(
            f"- **{s['Source']}** - [{s['Link']}]({s['Link']}) · {s['Use in dashboard']}"
            for s in SOURCES
        )
    )

    ui.section("Harmonised dataset schema", "The core budget table follows the project data model.")
    schema = pd.DataFrame(
        [
            ("year", "Financial year", "2024"),
            ("government_level", "Federal or state", "Federal"),
            ("state", "State name, or Nigeria for federal records", "Kano"),
            ("mda", "Ministry, department or agency", "Nigeria Centre for Disease Control"),
            ("programme", "Health programme or activity", "Immunisation"),
            ("economic_class", "Personnel, overhead or capital", "Capital"),
            ("approved_budget", "Original approved allocation (naira)", "1,592,600,000,000"),
            ("revised_budget", "Revised appropriation (naira)", "1,650,000,000,000"),
            ("amount_released", "Actual cash releases (naira)", "1,450,000,000,000"),
            ("actual_expenditure", "Reported expenditure (naira)", "1,340,000,000,000"),
            ("population", "Relevant population denominator", "232,679,478"),
            ("source", "Original document or dataset", "Budget Office of the Federation"),
            ("data_status", "Provenance flag", "published_aggregate / modelled / official / derived"),
            ("notes", "Modelling or caveat note", "MDA split modelled"),
        ],
        columns=["Variable", "Description", "Example"],
    )
    st.dataframe(schema, width="stretch", hide_index=True)

    ui.section("Indicator definitions", "The exact calculations behind every number in the app.")
    formulas = [
        ("Health budget share", r"\frac{\text{Approved health budget}}{\text{Total approved government budget}}\times 100"),
        ("Budget release rate", r"\frac{\text{Amount released}}{\text{Approved health budget}}\times 100"),
        ("Budget execution rate", r"\frac{\text{Actual health expenditure}}{\text{Approved health budget}}\times 100"),
        ("Release utilisation rate", r"\frac{\text{Actual health expenditure}}{\text{Amount released}}\times 100"),
        ("Execution gap", r"\text{Approved health budget} - \text{Actual health expenditure}"),
        ("Health expenditure per capita", r"\frac{\text{Actual government health expenditure}}{\text{Relevant population}}"),
        (
            "Real health expenditure",
            r"\text{Nominal}_{t}\times\frac{\text{CPI}_{\text{base}}}{\text{CPI}_{t}}",
        ),
        (
            "Capital expenditure share",
            r"\frac{\text{Health capital expenditure}}{\text{Total health expenditure}}\times 100",
        ),
        (
            "MDA concentration (HHI)",
            r"\sum_{i=1}^{n}\left(\frac{\text{Spending}_{i}}{\text{Total spending}}\right)^2\times 10{,}000",
        ),
    ]
    for i in range(0, len(formulas), 3):
        cols = st.columns(3)
        for col, (name, formula) in zip(cols, formulas[i : i + 3]):
            with col:
                st.markdown(f"**{name}**")
                st.latex(formula)

    st.markdown(
        """
        **Interpretation notes**

        - **Release rate** measures cash availability; **execution rate** measures spending against approval.
          A high release rate with a low execution rate points to implementation or procurement constraints.
        - **Release utilisation** is conditional on cash being released and is the cleanest measure of whether
          ministries can convert cash into services.
        - **Per-capita spending** uses actual expenditure, not the approved budget, unless explicitly labelled.
        - **Consolidated government health spending** is not calculated. Federal and state series overlap through
          transfers and must be reconciled before they can be added.
        - **Real values** use the all-items CPI. A health-specific deflator would be preferable but is not
          consistently available for Nigeria.
        """
    )

    ui.section("Data hierarchy", "Which source wins when series conflict.")
    hierarchy = pd.DataFrame(
        [
            ("Federal allocations and expenditure", "Budget Office implementation reports; BudgIT"),
            ("State allocations and actual spending", "State audited financial statements; NGF database; BudgIT"),
            ("National health expenditure", "WHO GHED"),
            ("Inflation adjustment", "NBS CPI"),
            ("Per-capita calculations", "World Bank population; NBS state projections"),
            ("Cross-checking indicators", "National Health Financing Observatory"),
        ],
        columns=["Purpose", "Primary source"],
    )
    st.dataframe(hierarchy, width="stretch", hide_index=True)

    ui.section("Known limitations")
    st.markdown(
        """
        1. **Modelled splits.** The distribution of the federal envelope across MDAs, programmes and economic
           classes is modelled until budget line items are transcribed. State budgets, releases and expenditure
           are modelled end to end.
        2. **Definitional mismatch.** Federal budget classifications, state budgets and WHO health accounts use
           different boundaries. GHED includes all levels of government and standardised health accounts.
        3. **No consolidated government total.** Federal transfers to states can appear in both series. Adding
           them would double count.
        4. **Population uncertainty.** State population is derived from 2022 NBS shares applied to World Bank
           national totals. Per-capita rankings are sensitive to these denominators.
        5. **Nominal budget years.** Approved budgets are not directly comparable across years without
           deflation, and revised budgets or supplementary appropriations may not be captured.
        6. **CPI limitations.** The all-items CPI is not a health-specific price index. Real health spending may
           be understated when medical inflation runs above headline inflation.
        7. **GHED revisions.** WHO estimates are revised annually; values shown here are a snapshot.
        8. **2025 completeness.** The 2025 federal budget is the latest full year in this release; implementation
           data may still be revised.
        """
    )

    ui.section("Production checklist", "How to move from seed data to an auditable release.")
    st.markdown(
        """
        - Transcribe federal MDA and programme allocations from Budget Office appropriation acts and BudgIT
          state-of-states tables; set `data_status` to `reported`.
        - Replace federal release and expenditure rows with quarterly budget implementation reports; keep the
          source document and page reference in `notes`.
        - Transcribe state health allocations and actuals from NGF and audited financial statements; reconcile
          health-sector classification differences.
        - Recompute state population from a single NBS projection vintage and document the base year.
        - Re-run `python scripts/build_budget_data.py` only for modelled rows; official rows should bypass the
          generator.
        - Re-run the test suite: `python -m pytest -q`.
        """
    )

    ui.section("Integrity checks", "Automated checks run against the processed files.")
    checks = pd.DataFrame(data.data_integrity_checks())
    st.dataframe(checks, width="stretch", hide_index=True)

    ui.section("Download the data", "Processed files used by the dashboard.")
    combined = pd.concat(
        [
            data.load_federal()[
                [
                    "year",
                    "government_level",
                    "state",
                    "mda",
                    "programme",
                    "economic_class",
                    "approved_budget",
                    "revised_budget",
                    "amount_released",
                    "actual_expenditure",
                    "source",
                    "data_status",
                    "notes",
                ]
            ],
            data.load_states()[
                [
                    "year",
                    "government_level",
                    "state",
                    "mda",
                    "programme",
                    "economic_class",
                    "approved_budget",
                    "revised_budget",
                    "amount_released",
                    "actual_expenditure",
                    "source",
                    "data_status",
                    "notes",
                ]
            ],
        ],
        ignore_index=True,
    )
    c1, c2, c3 = st.columns(3)
    with c1:
        ui.download_button(combined, "Budget lines (CSV)", "nigeria_health_budget_harmonised.csv", "dl-combined")
    with c2:
        ui.download_button(data.load_totals(), "Government totals (CSV)", "nigeria_government_budgets.csv", "dl-totals")
    with c3:
        ui.download_button(data.load_population(), "Population (CSV)", "nigeria_population.csv", "dl-pop")
    c4, c5, c6 = st.columns(3)
    with c4:
        ui.download_button(data.load_cpi(), "CPI (CSV)", "nigeria_cpi.csv", "dl-cpi")
    with c5:
        ui.download_button(data.load_ghed(), "GHED benchmarks (CSV)", "ghed_africa.csv", "dl-ghed")
    with c6:
        ui.download_button(data.load_country_meta(), "Country metadata (CSV)", "country_meta.csv", "dl-meta")

    ui.section("Reproduce this dashboard", "Commands run from the project root.")
    st.code(
        """# 1. Install dependencies
pip install -r requirements.txt

# 2. Fetch official World Bank / WHO GHED series (network required once)
python scripts/fetch_worldbank.py

# 3. Build the calibrated federal and state budget dataset
python scripts/build_budget_data.py

# 4. Run tests
python -m pytest -q

# 5. Launch the dashboard
streamlit run app.py""",
        language="bash",
    )

    st.markdown(
        f"""
        **Suggested citation.** Nigeria's Health Budget Dashboard (v{config.DATA_VERSION}, {config.DATA_UPDATED}).
        Public finance analytics project. Federal and state budget lines are a calibrated research dataset;
        official macro and health-financing series are sourced from the World Bank and WHO GHED.
        """
    )

    ui.footer()
