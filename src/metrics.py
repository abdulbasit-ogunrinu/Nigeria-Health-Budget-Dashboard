"""Analytical indicators used across the dashboard.

All functions are pure and unit-tested in tests/test_metrics.py. Ratios return
NaN rather than raising when a denominator is zero or missing.
"""

from __future__ import annotations

import math

import numpy as np
import pandas as pd


def safe_div(numerator, denominator):
    """Element-wise division that returns NaN for zero/missing denominators."""
    num = pd.to_numeric(numerator, errors="coerce")
    den = pd.to_numeric(denominator, errors="coerce")
    if np.isscalar(num) and np.isscalar(den):
        if pd.isna(den) or den == 0:
            return float("nan")
        return num / den
    if np.isscalar(den):
        den = pd.Series([den] * len(num), index=getattr(num, "index", None))
    return num / den.replace({0: np.nan})


def add_execution_metrics(
    df: pd.DataFrame,
    approved: str = "approved_budget",
    released: str = "amount_released",
    actual: str = "actual_expenditure",
) -> pd.DataFrame:
    """Add release, execution, utilisation rates and the execution gap.

    Rates are expressed in percentage points (0-100), not fractions.
    """
    out = df.copy()
    out["release_rate"] = safe_div(out[released], out[approved]) * 100
    out["execution_rate"] = safe_div(out[actual], out[approved]) * 100
    out["utilisation_rate"] = safe_div(out[actual], out[released]) * 100
    out["execution_gap"] = out[approved] - out[actual]
    return out


def health_share(
    health_budget, total_budget
):
    """Health allocation as a share of the total government budget (%)."""
    return safe_div(health_budget, total_budget) * 100


def per_capita(expenditure, population):
    """Expenditure per person in the same currency unit as expenditure."""
    return safe_div(expenditure, population)


def real_value(nominal, cpi, year, base_year):
    """Deflate a nominal amount to `base_year` prices.

    `cpi` may be a mapping-like Series indexed by year or a DataFrame with
    `year` and `cpi` columns.
    """
    if isinstance(cpi, pd.DataFrame):
        series = cpi.set_index("year")["cpi"]
    else:
        series = pd.Series(cpi)
    if base_year not in series.index or year not in series.index:
        return float("nan")
    return float(nominal) * float(series.loc[base_year]) / float(series.loc[year])


def add_real_metrics(
    df: pd.DataFrame,
    cpi: pd.DataFrame,
    base_year: int,
    amount_cols: tuple[str, ...] = ("approved_budget", "actual_expenditure"),
) -> pd.DataFrame:
    """Add CPI-deflated columns named `real_<amount>`."""
    cpi_series = cpi.set_index("year")["cpi"]
    out = df.copy()
    deflator = out["year"].map(cpi_series) / float(cpi_series.loc[base_year])
    for col in amount_cols:
        out[f"real_{col}"] = out[col] / deflator
    return out


def cagr(start_value: float, end_value: float, periods: int) -> float:
    """Compound annual growth rate in percent."""
    if periods <= 0 or start_value is None or end_value is None:
        return float("nan")
    if start_value <= 0 or end_value <= 0:
        return float("nan")
    return ((end_value / start_value) ** (1 / periods) - 1) * 100


def yoy_growth(series: pd.Series) -> pd.Series:
    """Year-on-year growth in percent."""
    values = pd.to_numeric(series, errors="coerce")
    return values.pct_change(fill_method=None) * 100


def top_n_share(values: pd.Series, n: int = 5) -> float:
    """Share of the total held by the n largest positive values (%)."""
    clean = pd.to_numeric(values, errors="coerce").dropna()
    clean = clean[clean > 0]
    if clean.empty:
        return float("nan")
    return float(clean.nlargest(min(n, len(clean))).sum() / clean.sum() * 100)


def hhi(values: pd.Series) -> float:
    """Herfindahl-Hirschman Index on shares, scaled 0-10,000.

    0 = perfectly dispersed, 10,000 = a single recipient.
    """
    clean = pd.to_numeric(values, errors="coerce").dropna()
    clean = clean[clean > 0]
    if clean.empty:
        return float("nan")
    shares = clean / clean.sum()
    return float((shares**2).sum() * 10_000)


def weighted_mean(values: pd.Series, weights: pd.Series) -> float:
    """Weighted mean, ignoring pairs with missing or non-positive weights."""
    val = pd.to_numeric(values, errors="coerce")
    wgt = pd.to_numeric(weights, errors="coerce")
    mask = val.notna() & wgt.notna() & (wgt > 0)
    if not mask.any():
        return float("nan")
    return float(np.average(val[mask], weights=wgt[mask]))


def fmt_pp(value: float, digits: int = 1) -> str:
    """Format a percentage-point value with sign."""
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return "n/a"
    return f"{value:+.{digits}f} pp"


def gap_pp(value: float, target: float) -> float:
    """Difference from a target in percentage points."""
    return float(value) - float(target)


def growth(first: float, last: float) -> float:
    """Simple percentage change between two values."""
    if first in (0, None) or last is None or pd.isna(first) or pd.isna(last):
        return float("nan")
    return (last / first - 1) * 100
