"""Unit tests for the analytical indicators in ``src.metrics``."""

from __future__ import annotations

import math

import numpy as np
import pandas as pd
import pytest

from src import metrics


def test_safe_div_returns_nan_for_zero_denominator():
    result = metrics.safe_div(pd.Series([10, 20]), pd.Series([2, 0]))
    assert result.iloc[0] == 5
    assert math.isnan(result.iloc[1])


def test_execution_metrics_are_in_percentage_points():
    df = pd.DataFrame(
        {
            "approved_budget": [1000.0],
            "amount_released": [900.0],
            "actual_expenditure": [800.0],
        }
    )
    out = metrics.add_execution_metrics(df)
    assert out.loc[0, "release_rate"] == pytest.approx(90.0)
    assert out.loc[0, "execution_rate"] == pytest.approx(80.0)
    assert out.loc[0, "utilisation_rate"] == pytest.approx(88.888, rel=1e-3)
    assert out.loc[0, "execution_gap"] == pytest.approx(200.0)


def test_execution_metrics_do_not_mutate_input():
    df = pd.DataFrame(
        {
            "approved_budget": [100.0],
            "amount_released": [90.0],
            "actual_expenditure": [80.0],
        }
    )
    metrics.add_execution_metrics(df)
    assert "execution_rate" not in df.columns


def test_health_share_uses_total_budget():
    assert metrics.health_share(500.0, 10_000.0) == pytest.approx(5.0)


def test_per_capita_handles_missing_population():
    assert metrics.per_capita(1000.0, 100.0) == pytest.approx(10.0)
    assert math.isnan(metrics.per_capita(1000.0, 0))


def test_real_value_deflates_to_base_year():
    cpi = pd.Series({2015: 100.0, 2020: 160.0, 2025: 250.0})
    # 160 nominal in 2020 is 250 in 2025 prices.
    assert metrics.real_value(160.0, cpi, 2020, 2025) == pytest.approx(250.0)
    # A value already in base-year prices is unchanged.
    assert metrics.real_value(250.0, cpi, 2025, 2025) == pytest.approx(250.0)


def test_add_real_metrics_accepts_dataframe_and_series():
    cpi = pd.DataFrame({"year": [2015, 2025], "cpi": [100.0, 200.0]})
    df = pd.DataFrame(
        {
            "year": [2015, 2025],
            "approved_budget": [100.0, 300.0],
            "actual_expenditure": [80.0, 240.0],
        }
    )
    out = metrics.add_real_metrics(df, cpi, 2025)
    assert out.loc[0, "real_approved_budget"] == pytest.approx(200.0)
    assert out.loc[1, "real_approved_budget"] == pytest.approx(300.0)
    assert out.loc[0, "real_actual_expenditure"] == pytest.approx(160.0)


def test_cagr():
    assert metrics.cagr(100.0, 200.0, 1) == pytest.approx(100.0)
    assert metrics.cagr(100.0, 400.0, 2) == pytest.approx(100.0)
    assert math.isnan(metrics.cagr(0, 100.0, 2))
    assert math.isnan(metrics.cagr(100.0, 200.0, 0))


def test_top_n_share_and_hhi():
    values = pd.Series([50.0, 30.0, 10.0, 5.0, 5.0])
    assert metrics.top_n_share(values, 1) == pytest.approx(50.0)
    assert metrics.top_n_share(values, 2) == pytest.approx(80.0)
    # Perfect monopoly
    assert metrics.hhi(pd.Series([100.0])) == pytest.approx(10_000.0)
    # Two equal recipients
    assert metrics.hhi(pd.Series([50.0, 50.0])) == pytest.approx(5_000.0)


def test_top_n_share_ignores_nan_and_negatives():
    result = metrics.top_n_share(pd.Series([10.0, np.nan, -5.0]), 2)
    assert result == pytest.approx(100.0)


def test_weighted_mean():
    values = pd.Series([10.0, 20.0])
    weights = pd.Series([1.0, 2.0])
    assert metrics.weighted_mean(values, weights) == pytest.approx(16.666, rel=1e-3)
    assert math.isnan(metrics.weighted_mean(pd.Series([1.0]), pd.Series([0.0])))


def test_yoy_growth():
    growth = metrics.yoy_growth(pd.Series([100.0, 120.0, 90.0]))
    assert math.isnan(growth.iloc[0])
    assert growth.iloc[1] == pytest.approx(20.0)
    assert growth.iloc[2] == pytest.approx(-25.0)


def test_gap_pp_and_fmt_pp():
    assert metrics.gap_pp(4.5, 15.0) == pytest.approx(-10.5)
    assert metrics.fmt_pp(-10.5) == "-10.5 pp"
    assert metrics.fmt_pp(float("nan")) == "n/a"
