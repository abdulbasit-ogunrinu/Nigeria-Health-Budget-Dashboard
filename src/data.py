"""Data loading, joins and derived analytical tables.

The app reads only from `data/processed`. Everything is cached so that page
navigation is instant. To refresh after replacing a source file, clear the
Streamlit cache (press `C` in the app) or restart the server.
"""

from __future__ import annotations

import json
from typing import Any

import pandas as pd
import streamlit as st

from src import config
from src.metrics import add_execution_metrics, add_real_metrics, health_share, per_capita

MONEY_COLS = [
    "approved_budget",
    "revised_budget",
    "amount_released",
    "actual_expenditure",
    "total_budget",
]

STATE_NAME_FIXES = {
    "Abuja Federal Capital Territory": "FCT",
    "Nassarawa": "Nasarawa",
    "Akwa Ibom": "Akwa Ibom",
}

# World Bank indicator IDs mapped to short analysis names.
GHED_SHORT_NAMES = {
    "SH.XPD.GHED.GE.ZS": "gghe_gge",
    "SH.XPD.GHED.GD.ZS": "gghe_gdp",
    "SH.XPD.GHED.PC.CD": "gghe_pc_usd",
    "SH.XPD.GHED.PP.CD": "gghe_pc_ppp",
    "SH.XPD.GHED.CH.ZS": "gghe_che",
    "SH.XPD.OOPC.CH.ZS": "oop_che",
    "SH.XPD.CHEX.GD.ZS": "che_gdp",
    "SH.XPD.CHEX.PC.CD": "che_pc_usd",
    "SH.XPD.EHEX.CH.ZS": "external_che",
    "SP.POP.TOTL": "population",
}


@st.cache_data(show_spinner=False)
def load_federal() -> pd.DataFrame:
    df = pd.read_csv(config.FEDERAL_FILE)
    df["year"] = df["year"].astype(int)
    for col in MONEY_COLS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


@st.cache_data(show_spinner=False)
def load_states() -> pd.DataFrame:
    df = pd.read_csv(config.STATE_FILE)
    df["year"] = df["year"].astype(int)
    for col in MONEY_COLS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


@st.cache_data(show_spinner=False)
def load_totals() -> pd.DataFrame:
    df = pd.read_csv(config.TOTALS_FILE)
    df["year"] = df["year"].astype(int)
    df["total_budget"] = pd.to_numeric(df["total_budget"], errors="coerce")
    return df


@st.cache_data(show_spinner=False)
def load_population() -> pd.DataFrame:
    df = pd.read_csv(config.POPULATION_FILE)
    df["year"] = df["year"].astype(int)
    df["population"] = pd.to_numeric(df["population"], errors="coerce")
    return df


@st.cache_data(show_spinner=False)
def load_cpi() -> pd.DataFrame:
    df = pd.read_csv(config.CPI_FILE)
    df["year"] = df["year"].astype(int)
    df["cpi"] = pd.to_numeric(df["cpi"], errors="coerce")
    return df.dropna(subset=["cpi"]).sort_values("year")


@st.cache_data(show_spinner=False)
def load_ghed() -> pd.DataFrame:
    df = pd.read_csv(config.GHED_FILE)
    df["year"] = df["year"].astype(int)
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df["indicator_code"] = df["indicator_code"].map(GHED_SHORT_NAMES).fillna(df["indicator_code"])
    return df.dropna(subset=["value"])


@st.cache_data(show_spinner=False)
def load_country_meta() -> pd.DataFrame:
    return pd.read_csv(config.COUNTRY_META_FILE)


@st.cache_data(show_spinner=False)
def load_geojson() -> dict[str, Any]:
    data = json.loads(config.GEOJSON_FILE.read_text(encoding="utf-8"))
    valid_states = set(load_states()["state"].unique())
    for feature in data["features"]:
        props = feature.get("properties", {})
        raw = props.get("shapeName", "")
        name = STATE_NAME_FIXES.get(raw, raw)
        props["state"] = name
        props["matched"] = name in valid_states
    return data


def years_available() -> list[int]:
    return sorted(load_federal()["year"].unique().tolist())


def latest_year() -> int:
    return max(years_available())


def base_price_year() -> int:
    """Most recent year with a CPI observation (deflation base)."""
    return int(load_cpi()["year"].max())


@st.cache_data(show_spinner=False)
def federal_annual() -> pd.DataFrame:
    fed = load_federal()
    grouped = (
        fed.groupby("year", as_index=False)[
            ["approved_budget", "revised_budget", "amount_released", "actual_expenditure"]
        ]
        .sum()
        .sort_values("year")
    )
    totals = load_totals()
    totals = totals[totals["government_level"] == "Federal"][["year", "total_budget"]]
    pop = load_population()
    pop = pop[pop["state"] == "Nigeria"][["year", "population"]]
    cpi = load_cpi()

    out = grouped.merge(totals, on="year", how="left").merge(pop, on="year", how="left")
    out = add_execution_metrics(out)
    out["health_share"] = health_share(out["approved_budget"], out["total_budget"])
    out["per_capita"] = per_capita(out["actual_expenditure"], out["population"])
    cpi_series = cpi.set_index("year")["cpi"]
    out["real_per_capita"] = out["per_capita"] * (
        cpi_series.loc[base_price_year()] / out["year"].map(cpi_series)
    )
    out = add_real_metrics(out, cpi, base_price_year())
    return out


@st.cache_data(show_spinner=False)
def state_annual() -> pd.DataFrame:
    states = load_states()
    totals = load_totals()
    totals = totals[totals["government_level"] == "State"][
        ["year", "state", "total_budget"]
    ]
    pop = load_population()
    pop = pop[pop["state"] != "Nigeria"][["year", "state", "population"]]
    cpi = load_cpi()

    out = states.merge(totals, on=["year", "state"], how="left").merge(
        pop, on=["year", "state"], how="left"
    )
    out = add_execution_metrics(out)
    out["health_share"] = health_share(out["approved_budget"], out["total_budget"])
    out["per_capita"] = per_capita(out["actual_expenditure"], out["population"])
    deflator = out["year"].map(cpi.set_index("year")["cpi"]) / cpi.set_index("year")["cpi"].loc[
        base_price_year()
    ]
    out["real_per_capita"] = out["per_capita"] / deflator
    out = add_real_metrics(out, cpi, base_price_year())
    return out


@st.cache_data(show_spinner=False)
def state_year(year: int) -> pd.DataFrame:
    return state_annual().loc[lambda d: d["year"] == year].copy()


@st.cache_data(show_spinner=False)
def state_aggregate_annual() -> pd.DataFrame:
    states = state_annual()
    out = (
        states.groupby("year", as_index=False)
        .agg(
            approved_budget=("approved_budget", "sum"),
            revised_budget=("revised_budget", "sum"),
            amount_released=("amount_released", "sum"),
            actual_expenditure=("actual_expenditure", "sum"),
            population=("population", "sum"),
            total_budget=("total_budget", "sum"),
        )
        .sort_values("year")
    )
    out = add_execution_metrics(out)
    out["health_share"] = health_share(out["approved_budget"], out["total_budget"])
    out["per_capita"] = per_capita(out["actual_expenditure"], out["population"])
    return out


@st.cache_data(show_spinner=False)
def federal_distribution(year: int) -> pd.DataFrame:
    fed = load_federal()
    out = (
        fed.loc[fed["year"] == year]
        .groupby(["mda", "programme", "economic_class"], as_index=False)[
            ["approved_budget", "revised_budget", "amount_released", "actual_expenditure"]
        ]
        .sum()
    )
    return add_execution_metrics(out)


@st.cache_data(show_spinner=False)
def federal_economic_class_annual() -> pd.DataFrame:
    fed = load_federal()
    out = (
        fed.groupby(["year", "economic_class"], as_index=False)[
            ["approved_budget", "actual_expenditure"]
        ]
        .sum()
        .sort_values(["year", "economic_class"])
    )
    return out


@st.cache_data(show_spinner=False)
def ghed_wide() -> pd.DataFrame:
    ghed = load_ghed()
    wide = (
        ghed.pivot_table(
            index=["iso3", "country", "year"],
            columns="indicator_code",
            values="value",
            aggfunc="last",
        )
        .reset_index()
    )
    meta = load_country_meta()
    wide = wide.merge(meta[["iso3", "region"]], on="iso3", how="left")
    return wide


@st.cache_data(show_spinner=False)
def ghed_latest() -> pd.DataFrame:
    wide = ghed_wide()
    # Latest available year for each country, preferring the most recent year
    # with the headline financing ratios present.
    wide = wide.dropna(subset=["gghe_gge", "gghe_pc_usd"])
    idx = wide.groupby("iso3")["year"].idxmax()
    return wide.loc[idx].sort_values("country")


@st.cache_data(show_spinner=False)
def ghed_peer_year(year: int) -> pd.DataFrame:
    wide = ghed_wide()
    return wide.loc[wide["year"] == year].copy()


def available_ghed_years() -> list[int]:
    wide = ghed_wide()
    return sorted(wide.dropna(subset=["gghe_gge"])["year"].unique().tolist())


@st.cache_data(show_spinner=False)
def data_quality_summary() -> pd.DataFrame:
    fed = load_federal()
    states = load_states()
    rows = [
        {
            "Dataset": "Federal health budget",
            "File": "federal_health_budget.csv",
            "Coverage": f"{fed['year'].min()}-{fed['year'].max()}",
            "Rows": len(fed),
            "Status": "Published totals; modelled split",
        },
        {
            "Dataset": "State health budget",
            "File": "state_health_budget.csv",
            "Coverage": f"{states['year'].min()}-{states['year'].max()}",
            "Rows": len(states),
            "Status": "Modelled / calibrated",
        },
        {
            "Dataset": "Government budget totals",
            "File": "government_budgets.csv",
            "Coverage": f"{load_totals()['year'].min()}-{load_totals()['year'].max()}",
            "Rows": len(load_totals()),
            "Status": "Published federal; modelled state",
        },
        {
            "Dataset": "Population",
            "File": "population.csv",
            "Coverage": f"{load_population()['year'].min()}-{load_population()['year'].max()}",
            "Rows": len(load_population()),
            "Status": "Official national; derived state",
        },
        {
            "Dataset": "Consumer price index",
            "File": "cpi_nigeria.csv",
            "Coverage": f"{load_cpi()['year'].min()}-{load_cpi()['year'].max()}",
            "Rows": len(load_cpi()),
            "Status": "Official (World Bank / NBS)",
        },
        {
            "Dataset": "Health financing benchmarks",
            "File": "ghed_africa.csv",
            "Coverage": f"{load_ghed()['year'].min()}-{load_ghed()['year'].max()}",
            "Rows": len(load_ghed()),
            "Status": "Official (WHO GHED via World Bank)",
        },
    ]
    return pd.DataFrame(rows)


def data_integrity_checks() -> list[dict[str, Any]]:
    """Lightweight validation surfaced on the methodology page and in tests."""
    fed = load_federal()
    states = load_states()
    totals = load_totals()
    checks: list[dict[str, Any]] = []

    def add(name: str, passed: bool, detail: str) -> None:
        checks.append({"Check": name, "Passed": "Pass" if passed else "Review", "Detail": detail})

    add(
        "No negative monetary values",
        bool((fed[["approved_budget", "revised_budget", "amount_released", "actual_expenditure"]] >= 0).all().all()),
        "Federal budget lines are non-negative",
    )
    add(
        "Spending does not exceed releases",
        bool((fed["actual_expenditure"] <= fed["amount_released"] + 1).all()),
        "Federal actual expenditure <= releases in every row",
    )
    add(
        "Releases do not exceed approved budget",
        bool((fed["amount_released"] <= fed["approved_budget"] + 1).all()),
        "Federal releases <= approved allocations in every row",
    )
    add(
        "State spending does not exceed releases",
        bool((states["actual_expenditure"] <= states["amount_released"] + 1).all()),
        "State actual expenditure <= releases in every row",
    )
    add(
        "Every state-year has a total budget",
        not totals.loc[totals["government_level"] == "State", "total_budget"].isna().any(),
        "State health shares can be computed for all rows",
    )
    add(
        "Population covers all budget years",
        set(fed["year"]).issubset(set(load_population().loc[load_population()["state"] == "Nigeria", "year"])),
        "National population available for every federal year",
    )
    return checks
