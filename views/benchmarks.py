"""Benchmarks: Nigeria against African peers and health-financing commitments."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src import charts, config, data, ui


def _safe(value) -> float:
    return float(value) if pd.notna(value) else float("nan")


def render() -> None:
    ui.page_header(
        title="International comparison",
        subtitle=(
            "Nigeria's government health spending compared with selected African countries, "
            "using WHO Global Health Expenditure Database indicators."
        ),
    )

    wide = data.ghed_wide()
    health_years = sorted(
        wide.dropna(subset=["gghe_gge"])["year"].unique().tolist()
    )
    latest_available = int(max(health_years))
    year = st.selectbox(
        "Comparison year",
        options=list(reversed(health_years)),
        index=0,
        key="bench_year",
        help="The most recent year with GHED government health expenditure data for most countries.",
    )
    year = int(year)

    meta = data.load_country_meta()
    all_countries = sorted(wide.loc[wide["year"] == year, "country"].dropna().unique())
    defaults = [c for c in config.DEFAULT_PEERS if c in all_countries]
    selected = st.multiselect(
        "Countries",
        options=all_countries,
        default=defaults,
        key="bench_countries",
        help="Nigeria is always included in the headline comparison.",
    )
    if "Nigeria" not in selected:
        selected = ["Nigeria"] + selected

    peer_year = data.ghed_peer_year(year)
    peer_year = peer_year[peer_year["country"].isin(selected)].copy()
    nigeria_row = peer_year.loc[peer_year["country"] == "Nigeria"]
    ng = nigeria_row.iloc[0] if not nigeria_row.empty else None
    peers_only = peer_year[peer_year["country"] != "Nigeria"]

    ng_gge = _safe(ng["gghe_gge"]) if ng is not None else float("nan")
    ng_pc = _safe(ng["gghe_pc_usd"]) if ng is not None else float("nan")
    ng_oop = _safe(ng["oop_che"]) if ng is not None else float("nan")
    ng_gdp = _safe(ng["gghe_gdp"]) if ng is not None else float("nan")
    peer_gge_med = peers_only["gghe_gge"].median()
    peer_pc_med = peers_only["gghe_pc_usd"].median()
    peer_oop_med = peers_only["oop_che"].median()

    abuja_gap = config.ABUJA_TARGET - ng_gge
    abuja_note = (
        f"{abuja_gap:.1f} pp below the 15% target"
        if abuja_gap >= 0
        else f"{abs(abuja_gap):.1f} pp above the 15% target"
    )

    ui.kpi_grid(
        [
            {
                "label": f"Government health spending · {year}",
                "value": ui.format_pct(ng_gge),
                "delta": abuja_note,
                "tone": "down" if ng_gge < config.ABUJA_TARGET else "up",
                "foot": "of general government expenditure (GGHE-D)",
            },
            {
                "label": "Government health per person",
                "value": ui.format_usd(ng_pc),
                "delta": f"{(ng_pc / peer_pc_med - 1) * 100:+.1f}% vs peer median" if peer_pc_med else "",
                "tone": "up" if ng_pc >= peer_pc_med else "down",
                "foot": f"peer median {ui.format_usd(peer_pc_med)}",
            },
            {
                "label": "Out-of-pocket share",
                "value": ui.format_pct(ng_oop),
                "delta": (
                    f"{ng_oop - peer_oop_med:+.1f} pp vs peer median"
                    if pd.notna(peer_oop_med)
                    else ""
                ),
                "tone": "down" if ng_oop > peer_oop_med else "up",
                "foot": "share of current health spending paid by households",
            },
            {
                "label": "Government health spending",
                "value": ui.format_pct(ng_gdp),
                "foot": "of GDP (GGHE-D as % of GDP)",
            },
        ]
    )

    ui.notice(
        "GHED figures use standardised national health accounts and cover all levels of government, "
        "so they are not directly comparable with the federal-budget share on the allocation page. The Abuja target "
        "is defined against general government expenditure."
    )

    ui.section(
        f"Government health spending as a share of government expenditure · {year}",
        "Dotted line is the 15% Abuja Declaration commitment.",
    )
    bar_data = peer_year.dropna(subset=["gghe_gge"]).sort_values("gghe_gge")
    ui.plot(
        charts.benchmark_bar(
            bar_data,
            "gghe_gge",
            "GGHE as % of general government expenditure",
            suffix="%",
            target=config.ABUJA_TARGET,
            height=max(360, 26 * len(bar_data) + 80),
        )
    )
    ui.source_note("Source: WHO GHED via World Bank WDI (SH.XPD.GHED.GE.ZS). Latest values may include estimates.")

    left, right = st.columns(2, gap="large")
    with left:
        ui.section("Spending per person", f"Government health expenditure per capita, current US$, {year}.")
        pc_data = peer_year.dropna(subset=["gghe_pc_usd"]).sort_values("gghe_pc_usd")
        ui.plot(
            charts.benchmark_bar(
                pc_data,
                "gghe_pc_usd",
                "Government health spending per capita",
                suffix="",
                height=max(360, 26 * len(pc_data) + 80),
            )
        )
        ui.source_note("Source: WHO GHED (SH.XPD.GHED.PC.CD). Current US$, not adjusted for purchasing power.")
    with right:
        ui.section(
            "Financial protection",
            "Higher out-of-pocket spending usually signals weaker prepayment and greater financial hardship.",
        )
        ui.plot(charts.benchmark_scatter(peer_year.dropna(subset=["gghe_pc_usd", "oop_che"]), height=430))
        ui.source_note("Source: WHO GHED. Horizontal axis is logarithmic.")

    ui.section(
        "Nigeria against the peer median over time",
        "The shaded band is the interquartile range of the selected peer countries.",
    )
    trend_countries = ["Nigeria"] + [c for c in selected if c != "Nigeria"]
    trend = wide[wide["country"].isin(trend_countries)].dropna(subset=["gghe_gge"])
    ui.plot(charts.nigeria_vs_peers(trend, "gghe_gge", suffix="%", target=config.ABUJA_TARGET, height=350))
    ui.source_note("Source: WHO GHED. Peer median excludes Nigeria; band spans the 25th–75th percentile.")

    ui.section("Comparison table", f"Selected health-financing indicators for {year}.")
    table = peer_year[
        [
            "country",
            "region",
            "gghe_gge",
            "gghe_pc_usd",
            "gghe_pc_ppp",
            "oop_che",
            "gghe_che",
            "gghe_gdp",
            "che_gdp",
        ]
    ].sort_values("gghe_gge", ascending=False)
    st.dataframe(
        table.rename(
            columns={
                "country": "Country",
                "region": "Region",
                "gghe_gge": "GGHE % govt spending",
                "gghe_pc_usd": "GGHE per capita (US$)",
                "gghe_pc_ppp": "GGHE per capita (PPP $)",
                "oop_che": "OOP % health spending",
                "gghe_che": "GGHE % health spending",
                "gghe_gdp": "GGHE % GDP",
                "che_gdp": "Health spending % GDP",
            }
        ),
        width="stretch",
        hide_index=True,
        column_config={
            "GGHE % govt spending": st.column_config.NumberColumn(format="%.1f%%"),
            "GGHE per capita (US$)": st.column_config.NumberColumn(format="$%.1f"),
            "GGHE per capita (PPP $)": st.column_config.NumberColumn(format="$%.1f"),
            "OOP % health spending": st.column_config.NumberColumn(format="%.1f%%"),
            "GGHE % health spending": st.column_config.NumberColumn(format="%.1f%%"),
            "GGHE % GDP": st.column_config.NumberColumn(format="%.2f%%"),
            "Health spending % GDP": st.column_config.NumberColumn(format="%.2f%%"),
        },
    )
    with st.expander("Download the benchmark table"):
        ui.download_button(table, "Download CSV", f"nigeria_health_benchmarks_{year}.csv", "dl-bench")

    ui.footer()
