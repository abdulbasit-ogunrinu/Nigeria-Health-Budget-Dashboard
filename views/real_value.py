"""Real value: separating genuine spending growth from inflation."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src import charts, config, data, ui
from src.metrics import add_real_metrics, cagr, per_capita
from src.ui import style_fig


def render() -> None:
    ui.page_header(
        title="Real spending",
        subtitle=(
            "How much of the increase in naira health spending is real after inflation. "
            "Nominal amounts are converted to constant naira using the consumer price index."
        ),
    )

    cpi = data.load_cpi()
    years = [y for y in sorted(data.years_available()) if y in set(cpi["year"])]
    start, end = ui.year_filter(years)
    base = st.selectbox(
        "Constant price year",
        options=list(reversed([y for y in years if y <= end])),
        index=0,
        key="price_year",
        help="All amounts are expressed in naira of this year. The latest year is the default.",
    )
    base = int(base)
    level = st.radio("Government level", ["Federal", "All states"], horizontal=True, key="real_level")

    if level == "Federal":
        raw = data.federal_annual()
        label = "Federal"
    else:
        raw = data.state_aggregate_annual()
        label = "All states + FCT"

    period = ui.filter_period(raw, (start, end)).copy()
    period = add_real_metrics(period, cpi, base)
    deflator = period["year"].map(cpi.set_index("year")["cpi"]) / cpi.set_index("year")["cpi"].loc[base]
    period["real_per_capita"] = per_capita(period["real_actual_expenditure"], period["population"])

    first = period.iloc[0]
    row = period.iloc[-1]
    latest = int(row["year"])
    n = latest - int(first["year"])
    inflation_multiple = cpi.set_index("year").loc[latest, "cpi"] / cpi.set_index("year").loc[int(first["year"]), "cpi"]
    nominal_growth = (row["approved_budget"] / first["approved_budget"] - 1) * 100
    real_growth = (row["real_approved_budget"] / first["real_approved_budget"] - 1) * 100
    real_cagr = cagr(first["real_approved_budget"], row["real_approved_budget"], n)
    real_pc_growth = (row["real_per_capita"] / first["real_per_capita"] - 1) * 100

    ui.kpi_grid(
        [
            {
                "label": f"Nominal allocation · {latest}",
                "value": ui.format_naira(row["approved_budget"]),
                "foot": "as approved, current naira",
            },
            {
                "label": f"Real allocation · {base} prices",
                "value": ui.format_naira(row["real_approved_budget"]),
                "delta": f"{real_growth:+.1f}% since {int(first['year'])}",
                "tone": "up" if real_growth > 0 else "down",
                "foot": f"{real_cagr:.1f}% real CAGR",
            },
            {
                "label": "CPI increase",
                "value": f"{inflation_multiple:.1f}×",
                "delta": f"{nominal_growth - real_growth:+.1f} pp nominal-real gap",
                "tone": "down",
                "foot": f"consumer prices, {int(first['year'])} to {latest}",
            },
            {
                "label": "Real spend per person",
                "value": ui.format_naira(row["real_per_capita"], 0),
                "delta": f"{real_pc_growth:+.1f}% since {int(first['year'])}",
                "tone": "up" if real_pc_growth > 0 else "down",
                "foot": f"actual expenditure in {base} naira ÷ population",
            },
        ]
    )

    ui.notice(
        f"All real values are in <strong>{base} naira</strong>. When the base year is the latest year, nominal and "
        "real values are identical for that year. CPI is the World Bank and NBS all-items index (2010 = 100)."
    )

    ui.section(
        f"{label} health allocation: nominal versus real",
        f"Nominal spending grows with prices; the dashed line shows purchasing power in {base} naira.",
    )
    ui.plot(charts.nominal_real(period, base_year=base, height=380))
    ui.source_note(
        "Source: approved health budget deflated by the annual CPI. Using a GDP deflator or a health-specific "
        "price index would produce different real values; CPI is used because it is timely and comparable."
    )

    left, right = st.columns([1.35, 1], gap="large")
    with left:
        ui.section("Annual inflation", "Consumer price inflation over the selected period.")
        cpi_period = cpi.loc[(cpi["year"] >= start) & (cpi["year"] <= end)].copy()
        cpi_period["inflation"] = cpi_period["cpi"].pct_change(fill_method=None) * 100
        fig = go.Figure(
            go.Bar(
                x=cpi_period["year"],
                y=cpi_period["inflation"],
                marker_color=[config.COLORS["clay"] if v >= 20 else config.COLORS["gold"] for v in cpi_period["inflation"]],
                hovertemplate="%{x}: %{y:.1f}%<extra></extra>",
            )
        )
        style_fig(fig, height=310, show_legend=False)
        fig.update_yaxes(ticksuffix="%")
        fig.update_xaxes(dtick=1)
        ui.plot(fig)
        ui.source_note("Source: World Bank WDI (NBS CPI). Values are year-on-year changes in the annual index.")
    with right:
        ui.section("Real spending per person", "Real actual expenditure divided by population.")
        fig = go.Figure(
            go.Scatter(
                x=period["year"],
                y=period["real_per_capita"],
                mode="lines+markers",
                line=dict(color=config.COLORS["green"], width=3),
                marker=dict(size=7),
                fill="tozeroy",
                fillcolor="rgba(11,110,79,0.08)",
                hovertemplate="%{x}: ₦%{y:,.0f} per person<extra></extra>",
            )
        )
        style_fig(fig, height=310, show_legend=False)
        fig.update_yaxes(tickprefix="₦", tickformat=",.0f")
        fig.update_xaxes(dtick=1)
        ui.plot(fig)
        ui.source_note(f"Source: real actual health expenditure ÷ population, {base} prices.")

    ui.section(
        "Nominal and real growth",
        "Nominal growth includes price changes; real growth does not.",
    )
    growth = period[["year", "approved_budget", "real_approved_budget"]].copy()
    growth["nominal"] = growth["approved_budget"].pct_change(fill_method=None) * 100
    growth["real"] = growth["real_approved_budget"].pct_change(fill_method=None) * 100
    fig = go.Figure()
    fig.add_bar(
        x=growth["year"],
        y=growth["nominal"],
        name="Nominal growth",
        marker_color="#BFD6C7",
        hovertemplate="%{x} nominal: %{y:.1f}%<extra></extra>",
    )
    fig.add_bar(
        x=growth["year"],
        y=growth["real"],
        name="Real growth",
        marker_color=config.COLORS["green"],
        hovertemplate="%{x} real: %{y:.1f}%<extra></extra>",
    )
    style_fig(fig, height=340)
    fig.update_layout(barmode="group")
    fig.update_yaxes(ticksuffix="%")
    fig.update_xaxes(dtick=1)
    ui.plot(fig)
    ui.source_note("Annual percentage change. Real growth uses the constant-price series above.")

    ui.section("Real value table", f"All monetary values in billions of {base} naira.")
    table = period.copy()
    table["deflator"] = deflator.values
    table["nominal_bn"] = table["approved_budget"] / 1e9
    table["real_bn"] = table["real_approved_budget"] / 1e9
    table["nominal_pc"] = per_capita(table["approved_budget"], table["population"])
    table["nominal_growth"] = table["approved_budget"].pct_change(fill_method=None) * 100
    table["real_growth"] = table["real_approved_budget"].pct_change(fill_method=None) * 100
    st.dataframe(
        table[
            [
                "year",
                "nominal_bn",
                "deflator",
                "real_bn",
                "nominal_pc",
                "real_per_capita",
                "nominal_growth",
                "real_growth",
            ]
        ].rename(
            columns={
                "year": "Year",
                "nominal_bn": "Nominal (₦bn)",
                "deflator": "CPI deflator",
                "real_bn": f"Real (₦bn, {base})",
                "nominal_pc": "Nominal per person",
                "real_per_capita": "Real per person",
                "nominal_growth": "Nominal growth",
                "real_growth": "Real growth",
            }
        ),
        width="stretch",
        hide_index=True,
        column_config={
            "Nominal (₦bn)": st.column_config.NumberColumn(format="₦%.1f"),
            "CPI deflator": st.column_config.NumberColumn(format="%.3f"),
            f"Real (₦bn, {base})": st.column_config.NumberColumn(format="₦%.1f"),
            "Nominal per person": st.column_config.NumberColumn(format="₦%d"),
            "Real per person": st.column_config.NumberColumn(format="₦%d"),
            "Nominal growth": st.column_config.NumberColumn(format="%.1f%%"),
            "Real growth": st.column_config.NumberColumn(format="%.1f%%"),
        },
    )
    ui.source_note("Deflator = CPI(year) ÷ CPI(base year). Real value = nominal value ÷ deflator.")
    with st.expander("Download the real-value table"):
        ui.download_button(table, "Download CSV", f"nigeria_health_real_{start}_{end}.csv", "dl-real")

    ui.footer()
