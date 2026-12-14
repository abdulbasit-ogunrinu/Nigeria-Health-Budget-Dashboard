"""States: geographic variation, federal-state comparison and state performance."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src import charts, config, data, ui
from src.ui import style_fig


def render() -> None:
    ui.page_header(
        title="States and per-person spending",
        subtitle=(
            "How health spending per person varies across the 36 states and the FCT, "
            "and how state spending compares with federal spending."
        ),
    )

    states = data.state_annual()
    fed = data.federal_annual()
    start, end = ui.year_filter(data.years_available())
    states_period = ui.filter_period(states, (start, end))
    years = sorted(states_period["year"].unique().tolist())
    year = st.selectbox("Budget year", options=list(reversed(years)), index=0, key="state_year")
    year = int(year)

    latest_states = data.state_year(year)
    state_agg = data.state_aggregate_annual()
    fed_latest = fed.loc[fed["year"] == year].iloc[0]
    agg_latest = state_agg.loc[state_agg["year"] == year].iloc[0]

    highest = latest_states.loc[latest_states["per_capita"].idxmax()]
    lowest = latest_states.loc[latest_states["per_capita"].idxmin()]
    median_share = latest_states["health_share"].median()
    ratio = highest["per_capita"] / lowest["per_capita"] if lowest["per_capita"] else float("nan")

    ui.kpi_grid(
        [
            {
                "label": f"State health allocation · {year}",
                "value": ui.format_naira(agg_latest["approved_budget"]),
                "foot": "all 36 states and the FCT combined",
            },
            {
                "label": "Average state spend per person",
                "value": ui.format_naira(agg_latest["per_capita"], 0),
                "delta": f"{(agg_latest['per_capita'] / fed_latest['per_capita'] - 1) * 100:+.1f}% vs federal",
                "tone": "up" if agg_latest["per_capita"] > fed_latest["per_capita"] else "down",
                "foot": f"federal spend per person was {ui.format_naira(fed_latest['per_capita'], 0)}",
            },
            {
                "label": "Highest state per person",
                "value": ui.format_naira(highest["per_capita"], 0),
                "foot": f"{highest['state']} · {ratio:.1f}× the lowest ({lowest['state']})",
            },
            {
                "label": "State budget execution",
                "value": ui.format_pct(agg_latest["execution_rate"]),
                "foot": f"weighted across states; health share median {median_share:.1f}%",
            },
        ]
    )

    ui.notice(
        "State figures are <strong>not consolidated</strong> with federal spending. Federal transfers to states "
        "(including the Basic Health Care Provision Fund) can appear in both series, and state budgets vary in "
        "how they classify health. Use these comparisons as indicative, not as a consolidated government total."
    )

    tab_map, tab_compare, tab_table = st.tabs(
        ["  Per-capita map  ", "  Federal vs state  ", "  State table  "]
    )

    with tab_map:
        ui.section(
            f"Health spending per person · {year}",
            "Actual state health expenditure divided by state population. Darker means more spending per "
            "resident; the colour scale is clipped at the 5th–95th percentile so outliers such as Lagos do not "
            "flatten the ramp. Hover a state for exact values.",
        )
        ui.plot(charts.state_choropleth(latest_states, data.load_geojson(), height=500))
        ui.source_note(
            "Source: state budget data and NBS population projections. Boundaries: geoBoundaries (CC BY 4.0). "
            "Per-capita values are not adjusted for cross-border use of health facilities or state population uncertainty."
        )

        left, right = st.columns([1.05, 1], gap="large")
        with left:
            ui.section("Top and bottom states", "Ten highest and ten lowest states by spending per person.")
            ui.plot(charts.state_rank_chart(latest_states, top_n=10, height=430))
        with right:
            ui.section(
                "Spending per person versus health priority",
                "Does a higher health share of the state budget translate into more spending per resident?",
            )
            ui.plot(charts.state_scatter(latest_states, height=430))
            ui.source_note("Bubble size is state population. Colour shows the geopolitical zone.")

        zone = (
            latest_states.groupby("zone", as_index=False)
            .agg(
                states=("state", "nunique"),
                per_capita=("per_capita", "mean"),
                health_share=("health_share", "mean"),
                execution=("execution_rate", "mean"),
                population=("population", "sum"),
            )
            .sort_values("per_capita")
        )
        zone["weighted_pc"] = (
            latest_states.groupby("zone").apply(
                lambda d: d["actual_expenditure"].sum() / d["population"].sum(), include_groups=False
            )
        ).reindex(zone["zone"]).values
        ui.section("Geopolitical zone averages", f"Unweighted mean across states, {year}.")
        fig = go.Figure(
            go.Bar(
                x=zone["weighted_pc"],
                y=zone["zone"],
                orientation="h",
                marker_color=[config.ZONE_COLORS.get(z, config.COLORS["green"]) for z in zone["zone"]],
                text=[f"₦{v:,.0f}" for v in zone["weighted_pc"]],
                textposition="outside",
                hovertemplate="%{y}: ₦%{x:,.0f} per person<extra></extra>",
                cliponaxis=False,
            )
        )
        style_fig(fig, height=280, show_legend=False, margin=dict(l=10, r=70, t=10, b=10))
        fig.update_xaxes(tickprefix="₦", tickformat=",.0f", showgrid=True, gridcolor="#E9EDE5")
        fig.update_yaxes(showgrid=False)
        ui.plot(fig)
        ui.source_note("Weighted per-capita spending = total state expenditure in the zone ÷ total zone population.")

    with tab_compare:
        ui.section(
            "Federal and state spending per person",
            "Actual health expenditure per resident, 2015–2025. The two lines answer different questions and are not additive.",
        )
        ui.plot(charts.percapita_comparison(fed, state_agg, height=360))
        ui.source_note("Source: actual health expenditure ÷ population. State line aggregates all states and the FCT.")

        left, right = st.columns(2, gap="large")
        with left:
            ui.section("State health shares", f"Distribution of health as a share of total state budgets, {year}.")
            hist = go.Figure(
                go.Histogram(
                    x=latest_states["health_share"],
                    nbinsx=14,
                    marker_color=config.COLORS["green"],
                    opacity=0.85,
                    hovertemplate="%{x:.1f}%: %{y} states<extra></extra>",
                )
            )
            hist.add_vline(
                x=median_share,
                line_dash="dot",
                line_color=config.COLORS["gold"],
                annotation_text=f"median {median_share:.1f}%",
                annotation_position="top",
                annotation_font=dict(size=10, color="#8A6A1C"),
            )
            style_fig(hist, height=330, show_legend=False)
            hist.update_xaxes(ticksuffix="%")
            hist.update_yaxes(title=None)
            ui.plot(hist)
            ui.source_note("One observation per state. The Abuja 15% benchmark is not shown because state budget definitions vary.")
        with right:
            ui.section("Federal and state comparison", f"Headline comparison for {year}.")
            st.markdown(
                f"""
                <div style="background:#FFFFFF;border:1px solid #E1E6DE;border-radius:12px;padding:16px 18px;">
                  <table style="width:100%;border-collapse:collapse;font-size:0.8rem;">
                    <tr><td style="padding:6px 0;color:#5B6B63;">Approved health budget</td>
                        <td style="text-align:right;font-weight:600;">{ui.format_naira(fed_latest['approved_budget'])}</td>
                        <td style="text-align:right;font-weight:600;">{ui.format_naira(agg_latest['approved_budget'])}</td></tr>
                    <tr><td style="padding:6px 0;color:#5B6B63;">Actual health spending</td>
                        <td style="text-align:right;font-weight:600;">{ui.format_naira(fed_latest['actual_expenditure'])}</td>
                        <td style="text-align:right;font-weight:600;">{ui.format_naira(agg_latest['actual_expenditure'])}</td></tr>
                    <tr><td style="padding:6px 0;color:#5B6B63;">Spend per person</td>
                        <td style="text-align:right;font-weight:600;">{ui.format_naira(fed_latest['per_capita'], 0)}</td>
                        <td style="text-align:right;font-weight:600;">{ui.format_naira(agg_latest['per_capita'], 0)}</td></tr>
                    <tr><td style="padding:6px 0;color:#5B6B63;">Execution rate</td>
                        <td style="text-align:right;font-weight:600;">{ui.format_pct(fed_latest['execution_rate'])}</td>
                        <td style="text-align:right;font-weight:600;">{ui.format_pct(agg_latest['execution_rate'])}</td></tr>
                    <tr><td style="padding:6px 0;color:#5B6B63;">Health share of budget</td>
                        <td style="text-align:right;font-weight:600;">{ui.format_pct(fed_latest['health_share'])}</td>
                        <td style="text-align:right;font-weight:600;">{ui.format_pct(agg_latest['health_share'])}</td></tr>
                  </table>
                  <div style="display:flex;gap:12px;margin-top:10px;font-size:0.68rem;color:#7A8A82;">
                    <span style="flex:1;"></span><span style="width:80px;text-align:right;">Federal</span>
                    <span style="width:80px;text-align:right;">States</span>
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.markdown(
                f"""
                <div class="tiny" style="margin-top:10px;line-height:1.55;">
                  State spending per person is <strong>{agg_latest['per_capita'] / fed_latest['per_capita']:.2f}×</strong>
                  the federal figure in {year}. Because state budgets are closer to service delivery, this comparison
                  matters for primary care financing — but it excludes federal tertiary hospitals located in states.
                </div>
                """,
                unsafe_allow_html=True,
            )

        ui.section("Zone summary", f"Average state performance in {year}.")
        st.dataframe(
            zone.assign(
                per_capita=zone["per_capita"].round(0),
                health_share=zone["health_share"].round(1),
                execution=zone["execution"].round(1),
                population=zone["population"] / 1e6,
            )[
                ["zone", "states", "population", "per_capita", "health_share", "execution"]
            ].rename(
                columns={
                    "zone": "Zone",
                    "states": "States",
                    "population": "Population (m)",
                    "per_capita": "Mean spend per person",
                    "health_share": "Mean health share",
                    "execution": "Mean execution",
                }
            ),
            width="stretch",
            hide_index=True,
            column_config={
                "Population (m)": st.column_config.NumberColumn(format="%.1f"),
                "Mean spend per person": st.column_config.NumberColumn(format="₦%d"),
                "Mean health share": st.column_config.NumberColumn(format="%.1f%%"),
                "Mean execution": st.column_config.NumberColumn(format="%.1f%%"),
            },
        )

    with tab_table:
        ui.section("State scorecard", f"All indicators for {year}; search to filter.")
        search = st.text_input("Search state", placeholder="e.g. Kano", key="state_search")
        table = latest_states.copy()
        if search:
            table = table[table["state"].str.contains(search, case=False, na=False)]
        table["approved_bn"] = table["approved_budget"] / 1e9
        table["spent_bn"] = table["actual_expenditure"] / 1e9
        table["population_m"] = table["population"] / 1e6
        st.dataframe(
            table[
                [
                    "state",
                    "zone",
                    "population_m",
                    "approved_bn",
                    "spent_bn",
                    "per_capita",
                    "health_share",
                    "release_rate",
                    "execution_rate",
                ]
            ].rename(
                columns={
                    "state": "State",
                    "zone": "Zone",
                    "population_m": "Population (m)",
                    "approved_bn": "Approved (₦bn)",
                    "spent_bn": "Spent (₦bn)",
                    "per_capita": "Spend per person",
                    "health_share": "Health share",
                    "release_rate": "Release rate",
                    "execution_rate": "Execution rate",
                }
            ),
            width="stretch",
            hide_index=True,
            column_config={
                "Population (m)": st.column_config.NumberColumn(format="%.1f"),
                "Approved (₦bn)": st.column_config.NumberColumn(format="₦%.1f"),
                "Spent (₦bn)": st.column_config.NumberColumn(format="₦%.1f"),
                "Spend per person": st.column_config.NumberColumn(format="₦%d"),
                "Health share": st.column_config.NumberColumn(format="%.1f%%"),
                "Release rate": st.column_config.NumberColumn(format="%.1f%%"),
                "Execution rate": st.column_config.ProgressColumn(format="%.1f%%", min_value=0, max_value=100),
            },
        )
        ui.source_note("State population is a derived estimate; treat small differences between states with caution.")
        ui.download_button(
            latest_states,
            "Download state scorecard (CSV)",
            f"nigeria_state_health_{year}.csv",
            "dl-state",
        )

    ui.footer()
