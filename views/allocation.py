"""Allocation trends: how big is the health envelope and what priority does it get?"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src import charts, config, data, ui
from src.metrics import cagr


def render() -> None:
    ui.page_header(
        title="Federal health allocations",
        subtitle=(
            "How the federal health allocation has changed since 2015, what share of the federal budget "
            "it represents, and how it compares with state health allocations."
        ),
    )

    fed = data.federal_annual()
    states = data.state_aggregate_annual()
    states_detail = data.state_annual()
    start, end = ui.year_filter(data.years_available())
    period = ui.filter_period(fed, (start, end))
    state_period = ui.filter_period(states, (start, end))

    first = period.iloc[0]
    latest_row = period.iloc[-1]
    latest = int(latest_row["year"])
    n_years = latest - int(first["year"])

    total_growth = (latest_row["approved_budget"] / first["approved_budget"] - 1) * 100
    nominal_cagr = cagr(first["approved_budget"], latest_row["approved_budget"], n_years)
    real_cagr = cagr(first["real_approved_budget"], latest_row["real_approved_budget"], n_years)
    peak_idx = period["health_share"].idxmax()
    peak = period.loc[peak_idx]
    cumulative = period["approved_budget"].sum()

    ui.kpi_grid(
        [
            {
                "label": f"Approved health budget · {latest}",
                "value": ui.format_naira(latest_row["approved_budget"]),
                "delta": f"{total_growth:+.1f}% since {int(first['year'])}",
                "tone": "up" if total_growth > 0 else "down",
                "foot": f"{nominal_cagr:.1f}% nominal CAGR",
            },
            {
                "label": "Share of federal budget",
                "value": ui.format_pct(latest_row["health_share"]),
                "delta": f"{latest_row['health_share'] - first['health_share']:+.1f} pp since {int(first['year'])}",
                "tone": "up" if latest_row["health_share"] >= first["health_share"] else "down",
                "foot": f"peak of {peak['health_share']:.1f}% in {int(peak['year'])}",
            },
            {
                "label": "Real approved budget",
                "value": ui.format_naira(latest_row["real_approved_budget"]),
                "delta": f"{real_cagr:+.1f}% real CAGR",
                "tone": "up" if real_cagr > 0 else "down",
                "foot": f"in {data.base_price_year()} prices, adjusted with CPI",
            },
            {
                "label": "Approved over the period",
                "value": ui.format_naira(cumulative),
                "foot": f"sum of {int(first['year'])}–{latest} allocations",
            },
        ]
    )

    ui.section(
        "Federal health allocation, 2015–2025",
        "Bars show the approved allocation; the line shows annual nominal growth.",
    )
    left, right = st.columns([1.6, 1], gap="large")
    with left:
        ui.plot(charts.allocation_growth(period, height=370))
        ui.source_note(
            "Source: Budget Office of the Federation; BudgIT. Original appropriation, excluding supplementary budgets except where noted."
        )
    with right:
        st.markdown(
            f"""
            <div style="padding:16px 18px;background:#FFFFFF;border:1px solid #E1E6DE;border-radius:12px;">
              <div class="kpi-label">2015 to 2025</div>
              <div style="font-size:0.86rem;line-height:1.6;color:#33413A;margin-top:8px;">
                The nominal allocation rose from <strong>{ui.format_naira_bn(first['approved_budget'] / 1e9)}</strong>
                in {int(first['year'])} to <strong>{ui.format_naira_bn(latest_row['approved_budget'] / 1e9)}</strong>
                in {latest}, a <strong>{latest_row['approved_budget'] / first['approved_budget']:.1f}×</strong> increase.
                Over the same period the consumer price index rose
                <strong>{data.load_cpi().set_index('year').loc[latest, 'cpi'] / data.load_cpi().set_index('year').loc[int(first['year']), 'cpi']:.1f}×</strong>.
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(
            f"""
            <div style="margin-top:13px;padding:16px 18px;background:#EAF4EE;border:1px solid #CFE5D8;border-radius:6px;">
              <div class="kpi-label">Abuja benchmark</div>
              <div style="font-size:0.86rem;line-height:1.6;color:#214235;margin-top:8px;">
                Health has never reached <strong>{config.ABUJA_TARGET:.0f}%</strong> of the federal budget in this
                series. The highest share was <strong>{peak['health_share']:.1f}%</strong> in {int(peak['year'])};
                the lowest was <strong>{period['health_share'].min():.1f}%</strong>.
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    ui.section(
        "Health share of the federal budget",
        "The denominator is the total federal appropriation. A rising naira allocation can still mean a falling share.",
    )
    ui.plot(charts.health_share_trend(period, height=330))
    ui.source_note(
        "Source: approved federal health allocation ÷ total federal budget. Abuja Declaration target shown for context."
    )

    ui.section(
        "Federal and state allocations",
        "All 36 states and the FCT budget for health in addition to federal spending. The two series are not consolidated.",
    )
    left, right = st.columns([1.55, 1], gap="large")
    with left:
        ui.plot(charts.allocation_levels(fed, state_period, height=340))
        ui.source_note("Source: federal and state approved health budgets. State totals are modelled in this release.")
    with right:
        state_latest = state_period.iloc[-1]
        ratio = state_latest["approved_budget"] / latest_row["approved_budget"]
        state_latest_year = states_detail.loc[states_detail["year"] == latest]
        st.markdown(
            f"""
            <div style="padding:16px 18px;background:#FFFFFF;border:1px solid #E1E6DE;border-radius:12px;">
              <div class="kpi-label">State allocations · {latest}</div>
              <div style="font-size:1.5rem;font-weight:700;color:#182620;margin:6px 0 3px;">
                {ui.format_naira(state_latest['approved_budget'])}
              </div>
              <div class="tiny">{ratio:.2f}× the federal health allocation</div>
              <hr style="border:none;border-top:1px solid #E8ECE5;margin:12px 0;" />
              <div class="tiny" style="line-height:1.55;">
                Across states, the median health share of total state budgets was
                <strong>{state_latest_year['health_share'].median():.1f}%</strong>,
                ranging from <strong>{state_latest_year['health_share'].min():.1f}%</strong>
                to <strong>{state_latest_year['health_share'].max():.1f}%</strong>.
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    ui.section("Annual allocation", "Values in billions of naira unless stated otherwise.")
    table = period.copy()
    table["approved_bn"] = table["approved_budget"] / 1e9
    table["real_bn"] = table["real_approved_budget"] / 1e9
    table["total_bn"] = table["total_budget"] / 1e9
    table["yoy"] = table["approved_budget"].pct_change(fill_method=None) * 100
    display = table[
        ["year", "approved_bn", "real_bn", "yoy", "health_share", "total_bn", "release_rate", "execution_rate"]
    ].rename(
        columns={
            "year": "Year",
            "approved_bn": "Approved (₦bn)",
            "real_bn": f"Real approved (₦bn, {data.base_price_year()})",
            "yoy": "Nominal growth",
            "health_share": "Share of federal budget",
            "total_bn": "Total federal budget (₦bn)",
            "release_rate": "Release rate",
            "execution_rate": "Execution rate",
        }
    )
    st.dataframe(
        display,
        width="stretch",
        hide_index=True,
        column_config={
            "Year": st.column_config.NumberColumn(format="%d"),
            "Approved (₦bn)": st.column_config.NumberColumn(format="₦%.1f"),
            f"Real approved (₦bn, {data.base_price_year()})": st.column_config.NumberColumn(format="₦%.1f"),
            "Nominal growth": st.column_config.NumberColumn(format="%.1f%%"),
            "Share of federal budget": st.column_config.NumberColumn(format="%.1f%%"),
            "Total federal budget (₦bn)": st.column_config.NumberColumn(format="₦%.0f"),
            "Release rate": st.column_config.NumberColumn(format="%.1f%%"),
            "Execution rate": st.column_config.NumberColumn(format="%.1f%%"),
        },
    )
    ui.source_note(
        "Real values deflated with the World Bank/NBS consumer price index. Total federal budget in naira; "
        "do not sum the real column."
    )
    with st.expander("Download the annual allocation table"):
        ui.download_button(table, "Download CSV", f"nigeria_health_allocation_{start}_{end}.csv", "dl-alloc")

    ui.footer()
