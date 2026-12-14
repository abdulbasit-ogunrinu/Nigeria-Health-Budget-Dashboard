"""Budget execution: what happened between approval and spending?"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src import charts, config, data, ui


def render() -> None:
    ui.page_header(
        title="Budget execution",
        subtitle=(
            "How much of the approved federal health budget is released, how much is spent, "
            "and where funding stops between approval and expenditure."
        ),
    )

    fed = data.federal_annual()
    start, end = ui.year_filter(data.years_available())
    period = ui.filter_period(fed, (start, end))
    latest = int(period["year"].max())
    row = period.iloc[-1]
    prev = fed.loc[fed["year"] == latest - 1]
    prev_row = prev.iloc[0] if not prev.empty else None

    release_delta, release_tone = (
        ui.pp_delta_text(row["release_rate"], prev_row["release_rate"]) if prev_row is not None else ("", "flat")
    )
    exec_delta, exec_tone = (
        ui.pp_delta_text(row["execution_rate"], prev_row["execution_rate"]) if prev_row is not None else ("", "flat")
    )

    ui.kpi_grid(
        [
            {
                "label": f"Approved · {latest}",
                "value": ui.format_naira(row["approved_budget"]),
                "foot": "original appropriation",
            },
            {
                "label": "Released",
                "value": ui.format_naira(row["amount_released"]),
                "delta": release_delta,
                "tone": release_delta != "" and release_tone or "flat",
                "foot": f"{ui.format_pct(row['release_rate'])} of approved",
            },
            {
                "label": "Actually spent",
                "value": ui.format_naira(row["actual_expenditure"]),
                "delta": exec_delta,
                "tone": exec_delta != "" and exec_tone or "flat",
                "foot": f"{ui.format_pct(row['execution_rate'])} execution rate",
            },
            {
                "label": "Execution gap",
                "value": ui.format_naira(row["execution_gap"]),
                "foot": f"{ui.format_pct(row['execution_gap'] / row['approved_budget'] * 100)} of the approved budget",
            },
        ]
    )

    left, right = st.columns([1.35, 1], gap="large")
    with left:
        ui.section("Budget cycle", f"Approved, released and spent in {latest}.")
        ui.plot(charts.execution_funnel(row, height=290))
        ui.source_note("Source: budget implementation reports; modelled release and expenditure paths in this release.")
    with right:
        ui.section("Execution rates", "Each ratio measures a different stage of the budget cycle.")
        ui.progress_list(
            [
                ("Released ÷ approved", row["release_rate"], config.COLORS["gold"]),
                ("Spent ÷ approved", row["execution_rate"], config.COLORS["green"]),
                ("Spent ÷ released", row["utilisation_rate"], config.COLORS["slate"]),
            ]
        )
        released_not_spent = row["amount_released"] - row["actual_expenditure"]
        st.markdown(
            f"""
            <div style="margin-top:18px;padding:13px 15px;background:#F7F1E7;border:1px solid #EADFCB;border-radius:9px;">
              <div class="kpi-label">Released but not spent</div>
              <div style="font-size:1.28rem;font-weight:700;color:#7A5A13;margin-top:3px;">
                {ui.format_naira(released_not_spent)}
              </div>
              <div class="tiny" style="margin-top:2px;">{ui.format_pct(100 - row['utilisation_rate'])} of cash releases</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    ui.section(
        "Release and execution rates",
        "Release, execution and utilisation rates over the selected period.",
    )
    ui.plot(charts.execution_rates(period, height=340))
    ui.source_note(
        "Release rate = amount released ÷ approved. Execution rate = actual expenditure ÷ approved. "
        "Utilisation rate = actual expenditure ÷ amount released."
    )

    left, right = st.columns(2, gap="large")
    with left:
        ui.section("Execution gap", "Approved allocation minus actual expenditure.")
        ui.plot(charts.gap_trend(period, height=320))
    with right:
        class_data = data.federal_distribution(latest)
        class_data = (
            class_data.groupby("economic_class", as_index=False)[
                ["approved_budget", "amount_released", "actual_expenditure"]
            ]
            .sum()
        )
        from src.metrics import add_execution_metrics

        class_data = add_execution_metrics(class_data)
        ui.section("Capital versus recurrent", f"Execution by economic classification, {latest}.")
        ui.plot(charts.class_execution(class_data, height=320))

    ui.section("Execution by economic class", f"{latest}, in billions of naira.")
    class_display = class_data.copy()
    class_display["approved_bn"] = class_display["approved_budget"] / 1e9
    class_display["released_bn"] = class_display["amount_released"] / 1e9
    class_display["spent_bn"] = class_display["actual_expenditure"] / 1e9
    st.dataframe(
        class_display[
            ["economic_class", "approved_bn", "released_bn", "spent_bn", "release_rate", "execution_rate", "utilisation_rate"]
        ].rename(
            columns={
                "economic_class": "Economic class",
                "approved_bn": "Approved (₦bn)",
                "released_bn": "Released (₦bn)",
                "spent_bn": "Spent (₦bn)",
                "release_rate": "Release rate",
                "execution_rate": "Execution rate",
                "utilisation_rate": "Utilisation",
            }
        ),
        width="stretch",
        hide_index=True,
        column_config={
            "Approved (₦bn)": st.column_config.NumberColumn(format="₦%.1f"),
            "Released (₦bn)": st.column_config.NumberColumn(format="₦%.1f"),
            "Spent (₦bn)": st.column_config.NumberColumn(format="₦%.1f"),
            "Release rate": st.column_config.ProgressColumn(format="%.1f%%", min_value=0, max_value=100),
            "Execution rate": st.column_config.ProgressColumn(format="%.1f%%", min_value=0, max_value=100),
            "Utilisation": st.column_config.ProgressColumn(format="%.1f%%", min_value=0, max_value=100),
        },
    )

    ui.section("Annual scorecard", "Red flags mark execution below 70%; amber 70–85%; green above 85%.")
    score = period[
        ["year", "approved_budget", "amount_released", "actual_expenditure", "release_rate", "execution_rate", "execution_gap"]
    ].copy()
    score["approved_bn"] = score["approved_budget"] / 1e9
    score["released_bn"] = score["amount_released"] / 1e9
    score["spent_bn"] = score["actual_expenditure"] / 1e9
    score["gap_bn"] = score["execution_gap"] / 1e9
    score["status"] = pd.cut(
        score["execution_rate"],
        bins=[-0.01, 70, 85, 101],
        labels=["Below 70%", "70–85%", "Above 85%"],
    )
    st.dataframe(
        score[["year", "approved_bn", "released_bn", "spent_bn", "gap_bn", "release_rate", "execution_rate", "status"]].rename(
            columns={
                "year": "Year",
                "approved_bn": "Approved (₦bn)",
                "released_bn": "Released (₦bn)",
                "spent_bn": "Spent (₦bn)",
                "gap_bn": "Gap (₦bn)",
                "release_rate": "Release rate",
                "execution_rate": "Execution rate",
                "status": "Execution band",
            }
        ),
        width="stretch",
        hide_index=True,
        column_config={
            "Approved (₦bn)": st.column_config.NumberColumn(format="₦%.1f"),
            "Released (₦bn)": st.column_config.NumberColumn(format="₦%.1f"),
            "Spent (₦bn)": st.column_config.NumberColumn(format="₦%.1f"),
            "Gap (₦bn)": st.column_config.NumberColumn(format="₦%.1f"),
            "Release rate": st.column_config.NumberColumn(format="%.1f%%"),
            "Execution rate": st.column_config.NumberColumn(format="%.1f%%"),
        },
    )
    with st.expander("Download the annual execution table"):
        ui.download_button(score, "Download CSV", f"nigeria_health_execution_{start}_{end}.csv", "dl-exec")

    ui.footer()
