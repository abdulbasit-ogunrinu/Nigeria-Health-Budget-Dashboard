"""Distribution: who receives the health budget, and for what?"""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src import charts, config, data, ui
from src.metrics import hhi, top_n_share
from src.ui import style_fig


def _mda_bars(df: pd.DataFrame, height: int = 380) -> go.Figure:
    data_ = df.sort_values("actual_expenditure", ascending=True)
    fig = go.Figure()
    fig.add_bar(
        x=data_["approved_budget"] / 1e9,
        y=data_["mda"],
        orientation="h",
        name="Approved",
        marker_color="#CFE0D4",
        hovertemplate="Approved<br>%{y}: ₦%{x:,.1f}bn<extra></extra>",
    )
    fig.add_bar(
        x=data_["actual_expenditure"] / 1e9,
        y=data_["mda"],
        orientation="h",
        name="Spent",
        marker_color=config.COLORS["green"],
        hovertemplate="Spent<br>%{y}: ₦%{x:,.1f}bn<extra></extra>",
    )
    style_fig(fig, height=height, margin=dict(l=10, r=20, t=20, b=10))
    fig.update_layout(barmode="group", bargap=0.3)
    fig.update_xaxes(tickprefix="₦", ticksuffix="bn", tickformat=",.0f", showgrid=True, gridcolor="#E9EDE5")
    fig.update_yaxes(showgrid=False, tickfont=dict(size=10))
    return fig


def render() -> None:
    ui.page_header(
        title="Agencies and programmes",
        subtitle=(
            "Which ministries, departments, agencies and programmes receive federal health funding, "
            "and how spending is split between personnel, overhead and capital."
        ),
    )

    fed = data.federal_annual()
    start, end = ui.year_filter(data.years_available())
    period = ui.filter_period(fed, (start, end))
    years = sorted(period["year"].unique().tolist())
    latest = years[-1]
    year = st.selectbox("Budget year", options=list(reversed(years)), index=0, key="dist_year")

    dist = data.federal_distribution(int(year))
    mda = (
        dist.groupby("mda", as_index=False)[["approved_budget", "amount_released", "actual_expenditure"]]
        .sum()
        .sort_values("actual_expenditure", ascending=False)
    )
    total_actual = mda["actual_expenditure"].sum()
    total_approved = mda["approved_budget"].sum()
    top_mda = mda.iloc[0]
    top5 = top_n_share(mda["actual_expenditure"], 5)
    concentration = hhi(mda["actual_expenditure"])

    cls = (
        dist.groupby("economic_class", as_index=False)[["approved_budget", "actual_expenditure"]].sum()
    )
    capital_actual = cls.loc[cls["economic_class"] == "Capital", "actual_expenditure"].sum()
    capital_approved = cls.loc[cls["economic_class"] == "Capital", "approved_budget"].sum()
    capital_share = capital_actual / total_actual * 100 if total_actual else float("nan")
    capital_approved_share = capital_approved / total_approved * 100 if total_approved else float("nan")

    hhi_label = "highly concentrated" if concentration > 2500 else "moderately concentrated" if concentration > 1500 else "dispersed"

    ui.kpi_grid(
        [
            {
                "label": f"Largest recipient · {year}",
                "value": ui.format_pct(top_mda["actual_expenditure"] / total_actual * 100),
                "foot": top_mda["mda"],
            },
            {
                "label": "Top five MDAs",
                "value": ui.format_pct(top5),
                "foot": "share of federal health spending",
            },
            {
                "label": "Capital share of spending",
                "value": ui.format_pct(capital_share),
                "delta": f"{capital_share - capital_approved_share:+.1f} pp vs approved mix",
                "tone": "up" if capital_share >= capital_approved_share else "down",
                "foot": f"approved capital share was {ui.format_pct(capital_approved_share)}",
            },
            {
                "label": "MDA concentration (HHI)",
                "value": ui.format_number(concentration, 0),
                "foot": f"0 = dispersed · 10,000 = one recipient · {hhi_label}",
            },
        ]
    )

    ui.section(
        f"Federal health spending by agency and programme, {year}",
        "Rectangle size is actual expenditure. The hierarchy runs from ministry, department or agency to programme.",
    )
    ui.plot(charts.mda_treemap(dist, height=480))
    ui.source_note("Source: federal health budget lines. MDA and programme splits are modelled in this release.")

    left, right = st.columns([1.25, 1], gap="large")
    with left:
        ui.section("Largest agencies", "Approved allocation versus actual spending.")
        ui.plot(_mda_bars(mda, height=390))
    with right:
        ui.section("Concentration over time", "Top-five share of spending and the Herfindahl-Hirschman Index.")
        conc_rows = []
        for y in years:
            d = data.federal_distribution(int(y)).groupby("mda")["actual_expenditure"].sum()
            conc_rows.append({"year": y, "top5": top_n_share(d, 5), "hhi": hhi(d)})
        conc = pd.DataFrame(conc_rows)
        fig = go.Figure()
        fig.add_trace(
            go.Scatter(
                x=conc["year"],
                y=conc["top5"],
                mode="lines+markers",
                name="Top-five share",
                line=dict(color=config.COLORS["green"], width=2.8),
                marker=dict(size=6),
                hovertemplate="%{x}: %{y:.1f}% of spending<extra></extra>",
            )
        )
        style_fig(fig, height=330)
        fig.update_yaxes(ticksuffix="%", range=[0, 100])
        fig.update_xaxes(dtick=1)
        ui.plot(fig)
        st.markdown(
            f"""
            <div class="tiny" style="line-height:1.55;margin-top:6px;">
              In {year}, the five largest MDAs accounted for <strong>{top5:.1f}%</strong> of spending.
              HHI of <strong>{concentration:,.0f}</strong> indicates a {hhi_label} delivery landscape.
            </div>
            """,
            unsafe_allow_html=True,
        )

    ui.section(
        "Recurrent versus capital spending",
        "Personnel and overhead are recurrent; capital covers infrastructure and equipment. Shares are of actual expenditure.",
    )
    econ = data.federal_economic_class_annual()
    econ = ui.filter_period(econ, (int(years[0]), int(years[-1])))
    ui.plot(charts.composition(econ, height=350))
    ui.source_note("Source: federal health budget economic classification.")

    ui.section("Agency scorecard", "Values in billions of naira for the selected year.")
    mda_display = mda.copy()
    mda_display["share"] = mda_display["actual_expenditure"] / total_actual * 100
    mda_display["execution"] = mda_display["actual_expenditure"] / mda_display["approved_budget"] * 100
    mda_display["approved_bn"] = mda_display["approved_budget"] / 1e9
    mda_display["spent_bn"] = mda_display["actual_expenditure"] / 1e9
    mda_display["gap_bn"] = (mda_display["approved_budget"] - mda_display["actual_expenditure"]) / 1e9
    st.dataframe(
        mda_display[["mda", "approved_bn", "spent_bn", "gap_bn", "share", "execution"]].rename(
            columns={
                "mda": "MDA",
                "approved_bn": "Approved (₦bn)",
                "spent_bn": "Spent (₦bn)",
                "gap_bn": "Gap (₦bn)",
                "share": "Share of spending",
                "execution": "Execution rate",
            }
        ),
        width="stretch",
        hide_index=True,
        column_config={
            "Approved (₦bn)": st.column_config.NumberColumn(format="₦%.1f"),
            "Spent (₦bn)": st.column_config.NumberColumn(format="₦%.1f"),
            "Gap (₦bn)": st.column_config.NumberColumn(format="₦%.1f"),
            "Share of spending": st.column_config.NumberColumn(format="%.1f%%"),
            "Execution rate": st.column_config.ProgressColumn(format="%.1f%%", min_value=0, max_value=100),
        },
    )
    ui.source_note("Actual expenditure is used for the share and execution columns; approved allocation for the gap.")

    prog = (
        dist.groupby(["mda", "programme"], as_index=False)[["approved_budget", "actual_expenditure"]]
        .sum()
        .sort_values("actual_expenditure", ascending=False)
    )
    prog["share"] = prog["actual_expenditure"] / prog["actual_expenditure"].sum() * 100
    ui.section("Programme ranking", f"Top programmes by actual spending in {year}.")
    top_programmes = prog.head(15).copy()
    top_programmes["spent_bn"] = top_programmes["actual_expenditure"] / 1e9
    top_programmes["approved_bn"] = top_programmes["approved_budget"] / 1e9
    st.dataframe(
        top_programmes[["programme", "mda", "spent_bn", "share", "approved_bn"]].rename(
            columns={
                "programme": "Programme",
                "mda": "Lead MDA",
                "spent_bn": "Spent (₦bn)",
                "share": "Share of spending",
                "approved_bn": "Approved (₦bn)",
            }
        ),
        width="stretch",
        hide_index=True,
        column_config={
            "Spent (₦bn)": st.column_config.NumberColumn(format="₦%.1f"),
            "Approved (₦bn)": st.column_config.NumberColumn(format="₦%.1f"),
            "Share of spending": st.column_config.NumberColumn(format="%.1f%%"),
        },
    )
    with st.expander("Download the distribution table"):
        ui.download_button(
            dist,
            "Download CSV",
            f"nigeria_health_distribution_{year}.csv",
            "dl-dist",
        )

    ui.footer()
