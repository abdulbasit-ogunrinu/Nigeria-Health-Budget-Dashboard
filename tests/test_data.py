"""Integrity tests for the processed budget datasets.

These tests assert the invariants the dashboard relies on: coverage, key
relationships and the accounting identities behind each indicator.
"""

from __future__ import annotations

import math

import pandas as pd
import pytest

from src import config, data

YEARS = range(2015, 2026)


@pytest.fixture(scope="module")
def federal() -> pd.DataFrame:
    return data.load_federal()


@pytest.fixture(scope="module")
def states() -> pd.DataFrame:
    return data.load_states()


@pytest.fixture(scope="module")
def totals() -> pd.DataFrame:
    return data.load_totals()


@pytest.fixture(scope="module")
def population() -> pd.DataFrame:
    return data.load_population()


def test_required_files_exist():
    for path in [
        config.FEDERAL_FILE,
        config.STATE_FILE,
        config.TOTALS_FILE,
        config.POPULATION_FILE,
        config.CPI_FILE,
        config.GHED_FILE,
        config.COUNTRY_META_FILE,
        config.GEOJSON_FILE,
    ]:
        assert path.exists(), f"missing processed file: {path}"


def test_federal_schema(federal: pd.DataFrame):
    required = {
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
    }
    assert required.issubset(federal.columns)
    assert federal["government_level"].eq("Federal").all()


def test_state_schema_and_coverage(states: pd.DataFrame):
    required = {
        "year",
        "government_level",
        "state",
        "mda",
        "programme",
        "economic_class",
        "approved_budget",
        "actual_expenditure",
    }
    assert required.issubset(states.columns)
    assert states["government_level"].eq("State").all()
    # 36 states plus the FCT.
    assert states["state"].nunique() == 37
    assert states["year"].min() == 2015
    assert states["year"].max() == 2025


def test_budget_cycle_identities(federal: pd.DataFrame, states: pd.DataFrame):
    for frame, label in [(federal, "federal"), (states, "state")]:
        money = frame[["approved_budget", "revised_budget", "amount_released", "actual_expenditure"]]
        assert (money >= 0).all().all(), f"{label} has negative amounts"
        assert (frame["actual_expenditure"] <= frame["amount_released"] + 1).all(), (
            f"{label} spending exceeds releases"
        )
        assert (frame["amount_released"] <= frame["approved_budget"] + 1).all(), (
            f"{label} releases exceed approved budget"
        )


def test_every_state_year_has_a_total_budget(totals: pd.DataFrame, states: pd.DataFrame):
    state_totals = totals[totals["government_level"] == "State"]
    assert not state_totals["total_budget"].isna().any()
    pairs = set(zip(state_totals["year"], state_totals["state"]))
    missing = [
        (year, state)
        for (year, state) in zip(states["year"], states["state"])
        if (year, state) not in pairs
    ]
    assert not missing, f"missing state totals for: {sorted(set(missing))[:10]}"


def test_population_is_complete(population: pd.DataFrame):
    national = population[population["state"] == "Nigeria"]
    assert set(YEARS).issubset(set(national["year"]))
    assert (national["population"] > 0).all()
    assert population["population"].notna().all()


def test_federal_anchors_and_shares():
    annual = data.federal_annual()
    assert set(YEARS).issubset(set(annual["year"]))
    # Published headline anchors used for calibration.
    anchors = {2015: 237.0e9, 2024: 1592.6e9, 2025: 2480.0e9}
    for year, expected in anchors.items():
        actual = float(annual.loc[annual["year"] == year, "approved_budget"].iloc[0])
        assert actual == pytest.approx(expected, rel=1e-6)
    assert annual["health_share"].between(0, 100).all()
    assert annual["execution_rate"].between(0, 100).all()


def test_real_metrics_are_consistent():
    annual = data.federal_annual()
    cpi = data.load_cpi().set_index("year")["cpi"]
    base = data.base_price_year()
    row = annual.loc[annual["year"] == 2015].iloc[0]
    expected = row["approved_budget"] * cpi.loc[base] / cpi.loc[2015]
    assert row["real_approved_budget"] == pytest.approx(expected, rel=1e-9)
    # A higher nominal amount can still be a smaller real amount.
    assert annual["real_approved_budget"].notna().all()


def test_state_aggregate_equals_sum_of_states(states: pd.DataFrame):
    aggregate = data.state_aggregate_annual()
    manual = states.groupby("year")["approved_budget"].sum()
    for year, value in manual.items():
        row = aggregate.loc[aggregate["year"] == year]
        assert float(row["approved_budget"].iloc[0]) == pytest.approx(value, rel=1e-9)


def test_distribution_totals_match_annual(federal: pd.DataFrame):
    annual = data.federal_annual()
    for year in YEARS:
        distribution = data.federal_distribution(year)
        if distribution.empty:
            continue
        expected = float(annual.loc[annual["year"] == year, "approved_budget"].iloc[0])
        assert float(distribution["approved_budget"].sum()) == pytest.approx(expected, rel=1e-6)


def test_ghed_latest_values_are_plausible():
    latest = data.ghed_latest()
    nigeria = latest.loc[latest["country"] == "Nigeria"].iloc[0]
    assert 2000 <= int(nigeria["year"]) <= 2025
    assert 0 < nigeria["gghe_gge"] < 100
    assert 0 < nigeria["oop_che"] <= 100
    assert nigeria["gghe_pc_usd"] > 0


def test_geojson_covers_every_state(states: pd.DataFrame):
    geojson = data.load_geojson()
    names = {
        feature["properties"]["state"]
        for feature in geojson["features"]
        if feature["properties"].get("matched")
    }
    assert names == set(states["state"].unique())


def test_integrity_checks_all_pass():
    checks = data.data_integrity_checks()
    assert checks
    failed = [check for check in checks if check["Passed"] != "Pass"]
    assert not failed, failed
