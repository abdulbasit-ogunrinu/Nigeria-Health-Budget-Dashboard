"""Overview: the one-screen answer to 'what is happening to health spending?'"""

from __future__ import annotations

import streamlit as st

from src import charts, config, data, ui


def render() -> None:
    ui.page_header(
        title="Nigeria's health budget",
        subtitle=(
            "Federal and state health allocations from 2015 to 2025, what was released and spent, "
            "and how spending compares with the size of government, the population and WHO benchmarks."
        ),
    )

    ui.notice(
        "Federal health allocations and total budgets are anchored to published figures. "
        "Agency, programme and state breakdowns, releases and expenditure paths are modelled. "
        "Population, CPI and WHO benchmarks are official series. See Data and methodology before citing figures."
    )

    fed = data.federal_annual()
    states = data.state_aggregate_annual()
    years = data.years_available()
    start, end = ui.year_filter(years)
    fed_period = ui.filter_period(fed, (start, end))
    state_period = ui.filter_period(states, (start, end))

    latest = int(fed_period["year"].max())
    row = fed.loc[fed["year"] == latest].iloc[0]
    prev = fed.loc[fed["year"] == latest - 1]
    prev_row = prev.iloc[0] if not prev.empty else None
    total_budget = row["total_budget"]

    nominal_delta, nominal_tone = (
        ui.delta_text(row["approved_budget"], prev_row["approved_budget"]) if prev_row is not None else ("", "flat")
    )
    share_delta, share_tone = (
        ui.pp_delta_text(row["health_share"], prev_row["health_share"]) if prev_row is not None else ("", "flat")
    )
    exec_delta, exec_tone = (
        ui.pp_delta_text(row["execution_rate"], prev_row["execution_rate"]) if prev_row is not None else ("", "flat")
    )
    pc_delta, pc_tone = (
        ui.delta_text(row["per_capita"], prev_row["per_capita"]) if prev_row is not None else ("", "flat")
    )

    ui.kpi_grid(
        [
            {
                "label": f"Federal health allocation · {latest}",
                "value": ui.format_naira(row["approved_budget"]),
                "delta": nominal_delta,
                "tone": nominal_tone,
                "foot": f"of {ui.format_naira(total_budget)} total federal budget",
            },
            {
                "label": "Share of federal budget",
                "value": ui.format_pct(row["health_share"]),
                "delta": share_delta,
                "tone": share_tone,
                "foot": f"{config.ABUJA_TARGET - row['health_share']:.1f} pp below the 15% Abuja benchmark",
            },
            {
                "label": "Budget execution rate",
                "value": ui.format_pct(row["execution_rate"]),
                "delta": exec_delta,
                "tone": exec_tone,
                "foot": f"{ui.format_naira(row['actual_expenditure'])} spent against {ui.format_naira(row['approved_budget'])} approved",
            },
            {
                "label": "Federal spend per person",
                "value": ui.format_naira(row["per_capita"], 0),
                "delta": pc_delta,
                "tone": pc_tone,
                "foot": f"actual federal health expenditure ÷ {ui.format_number(row['population'] / 1e6, 1)}m people",
            },
        ]
    )

    left, right = st.columns([1.65, 1], gap="large")
    with left:
        ui.section(
            "Federal health allocation and spending",
            "Bars show the approved allocation and actual expenditure. The difference is funding that was not spent in the year.",
        )
        ui.plot(charts.federal_trend(fed_period, height=360))
        ui.source_note("Source: Budget Office of the Federation; BudgIT. Actual = cash-backed expenditure.")
    with right:
        ui.section(f"Execution scorecard · {latest}", "How the approved envelope moved through the budget cycle.")
        ui.progress_list(
            [
                (f"Released ({ui.format_naira(row['amount_released'])})", row["release_rate"], config.COLORS["gold"]),
                (f"Spent ({ui.format_naira(row['actual_expenditure'])})", row["execution_rate"], config.COLORS["green"]),
                ("Utilisation of releases", row["utilisation_rate"], config.COLORS["slate"]),
            ]
        )
        gap = row["execution_gap"]
        st.markdown(
            f"""
            <div style="margin-top:18px;padding:13px 15px;background:#FBF6E8;border:1px solid #ECDFC0;border-radius:9px;">
              <div class="kpi-label">Unspent against approval</div>
              <div style="font-size:1.35rem;font-weight:700;color:#7A5A13;margin-top:3px;">{ui.format_naira(gap)}</div>
              <div class="tiny" style="margin-top:2px;">{ui.format_pct(gap / row['approved_budget'] * 100)} of the {latest} approved health budget</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    ui.section(
        "Health share of the federal budget",
        "Health allocations remain below the 15% Abuja Declaration target in every year of the series.",
    )
    ui.plot(charts.health_share_trend(fed_period, height=330))
    ui.source_note(
        "Source: approved federal health allocation divided by total federal budget. The Abuja target is "
        "defined against total government expenditure, so it is an indicative benchmark rather than a like-for-like ratio."
    )

    state_latest = state_period.loc[state_period["year"] == latest]

    ui.section(
        "Federal and state spending per person",
        "The two series are shown separately because federal transfers and state spending overlap.",
    )
    left, right = st.columns([1.55, 1], gap="large")
    with left:
        ui.plot(charts.percapita_comparison(fed, states, height=320))
        ui.source_note("Source: actual health expenditure ÷ population. State series aggregates all 36 states and the FCT.")
    with right:
        state_row = state_latest.iloc[0] if not state_latest.empty else None
        fed_actual = row["actual_expenditure"]
        if state_row is not None:
            ratio = state_row["per_capita"] / row["per_capita"] if row["per_capita"] else float("nan")
            ui.kpi_grid(
                [
                    {
                        "label": f"State health allocation · {latest}",
                        "value": ui.format_naira(state_row["approved_budget"]),
                        "foot": "across all 36 states and the FCT",
                    },
                    {
                        "label": "State spending per person",
                        "value": ui.format_naira(state_row["per_capita"], 0),
                        "foot": f"{ratio:.2f}× the federal per-person figure",
                    },
                ],
                columns=1,
            )
            st.markdown(
                f"""
                <div class="tiny" style="margin-top:12px;line-height:1.55;">
                  Total state health spending was <strong>{ui.format_naira(state_row['actual_expenditure'])}</strong>,
                  or <strong>{ui.format_pct(state_row['actual_expenditure'] / (state_row['actual_expenditure'] + fed_actual) * 100)}</strong>
                  of the combined federal and state health spending shown here. The series are not consolidated.
                </div>
                """,
                unsafe_allow_html=True,
            )

    ui.footer()
