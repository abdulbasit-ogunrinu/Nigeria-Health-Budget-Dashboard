"""Reusable Plotly chart builders.

Charts receive tidy frames and return figures. Formatting is centralised in
`src/ui.py` so every page shares one visual language.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src import config
from src.ui import style_fig

C = config.COLORS

APPROVED = C["green"]
REVISED = "#A9C8BA"
RELEASED = C["gold"]
ACTUAL = C["green_light"]
GAP = C["clay"]


def _money_scale(values: pd.Series | np.ndarray) -> tuple[float, str]:
    peak = float(np.nanmax(np.abs(np.asarray(values, dtype=float)))) if len(values) else 0
    if peak >= 1_000_000_000_000:
        return 1e12, "trn"
    if peak >= 1_000_000_000:
        return 1e9, "bn"
    return 1e6, "m"


def money_axis(fig: go.Figure, values: pd.Series | np.ndarray, axis: str = "y") -> str:
    """Scale a money axis and return the unit label."""
    divisor, suffix = _money_scale(values)
    if axis == "y":
        fig.update_yaxes(tickprefix="₦", ticksuffix=suffix, tickformat=",.0f")
    else:
        fig.update_xaxes(tickprefix="₦", ticksuffix=suffix, tickformat=",.0f")
    return suffix


def federal_trend(df: pd.DataFrame, height: int = 380) -> go.Figure:
    values = pd.concat([df["approved_budget"], df["actual_expenditure"]])
    divisor, suffix = _money_scale(values)
    fig = go.Figure()
    fig.add_bar(
        x=df["year"],
        y=df["approved_budget"] / divisor,
        name="Approved",
        marker_color=APPROVED,
        hovertemplate="Approved<br>₦%{y:,.1f}" + suffix + "<extra></extra>",
    )
    fig.add_bar(
        x=df["year"],
        y=df["actual_expenditure"] / divisor,
        name="Actual expenditure",
        marker_color=ACTUAL,
        hovertemplate="Spent<br>₦%{y:,.1f}" + suffix + "<extra></extra>",
    )
    style_fig(fig, height=height)
    fig.update_layout(barmode="group", bargap=0.26, bargroupgap=0.06)
    fig.update_yaxes(tickprefix="₦", ticksuffix=suffix, tickformat=",.0f")
    fig.update_xaxes(dtick=1)
    return fig


def allocation_growth(df: pd.DataFrame, height: int = 380) -> go.Figure:
    """Approved allocation (bars) with year-on-year nominal growth (line)."""
    from plotly.subplots import make_subplots

    divisor, suffix = _money_scale(df["approved_budget"])
    growth = df["approved_budget"].pct_change(fill_method=None) * 100
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(
        go.Bar(
            x=df["year"],
            y=df["approved_budget"] / divisor,
            name="Approved allocation",
            marker_color=APPROVED,
            hovertemplate="Approved %{x}: ₦%{y:,.1f}" + suffix + "<extra></extra>",
        ),
        secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(
            x=df["year"],
            y=growth,
            mode="lines+markers",
            name="Nominal growth",
            line=dict(color=C["gold"], width=2.4),
            marker=dict(size=6),
            hovertemplate="Growth %{x}: %{y:.1f}%<extra></extra>",
        ),
        secondary_y=True,
    )
    style_fig(fig, height=height)
    fig.update_yaxes(tickprefix="₦", ticksuffix=suffix, tickformat=",.0f", secondary_y=False)
    fig.update_yaxes(ticksuffix="%", showgrid=False, secondary_y=True)
    fig.update_xaxes(dtick=1)
    return fig


def allocation_levels(fed: pd.DataFrame, states: pd.DataFrame, height: int = 360) -> go.Figure:
    values = pd.concat([fed["approved_budget"], states["approved_budget"]])
    divisor, suffix = _money_scale(values)
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=fed["year"],
            y=fed["approved_budget"] / divisor,
            mode="lines+markers",
            name="Federal",
            line=dict(color=APPROVED, width=3),
            marker=dict(size=6),
            hovertemplate="Federal %{x}: ₦%{y:,.1f}" + suffix + "<extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=states["year"],
            y=states["approved_budget"] / divisor,
            mode="lines+markers",
            name="All states + FCT",
            line=dict(color=C["gold"], width=3, dash="dot"),
            marker=dict(size=6),
            hovertemplate="States %{x}: ₦%{y:,.1f}" + suffix + "<extra></extra>",
        )
    )
    style_fig(fig, height=height)
    fig.update_yaxes(tickprefix="₦", ticksuffix=suffix, tickformat=",.0f")
    fig.update_xaxes(dtick=1)
    return fig


def health_share_trend(df: pd.DataFrame, height: int = 340, target: float = config.ABUJA_TARGET) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=df["year"],
            y=df["health_share"],
            mode="lines+markers",
            name="Federal health share",
            line=dict(color=APPROVED, width=3),
            marker=dict(size=7, color=APPROVED, line=dict(width=2, color="white")),
            hovertemplate="%{x}: %{y:.1f}%<extra></extra>",
        )
    )
    fig.add_hline(
        y=target,
        line_dash="dot",
        line_color=C["gold"],
        line_width=1.6,
        annotation_text=f"Abuja target {target:.0f}% of government spending",
        annotation_position="top left",
        annotation_font=dict(size=10, color="#8A6A1C"),
    )
    style_fig(fig, height=height, show_legend=False)
    fig.update_yaxes(ticksuffix="%", range=[0, max(16, float(df["health_share"].max()) * 1.2)])
    fig.update_xaxes(dtick=1)
    return fig


def execution_rates(df: pd.DataFrame, height: int = 350) -> go.Figure:
    fig = go.Figure()
    specs = [
        ("release_rate", "Release rate", RELEASED),
        ("execution_rate", "Execution rate", APPROVED),
        ("utilisation_rate", "Release utilisation", C["slate"]),
    ]
    for col, name, colour in specs:
        fig.add_trace(
            go.Scatter(
                x=df["year"],
                y=df[col],
                mode="lines+markers",
                name=name,
                line=dict(color=colour, width=2.4),
                marker=dict(size=6),
                hovertemplate="%{x}: %{y:.1f}%<extra>" + name + "</extra>",
            )
        )
    fig.add_hline(y=100, line_dash="dot", line_color="#A8B6AE", line_width=1)
    style_fig(fig, height=height)
    fig.update_yaxes(ticksuffix="%", range=[40, 105], dtick=10)
    fig.update_xaxes(dtick=1)
    return fig


def execution_funnel(row: pd.Series, height: int = 330) -> go.Figure:
    """Approved -> released -> spent, drawn as horizontal bars with rates."""
    labels = ["Approved", "Released", "Spent"]
    values = [
        float(row["approved_budget"]),
        float(row["amount_released"]),
        float(row["actual_expenditure"]),
    ]
    divisor, suffix = _money_scale(pd.Series(values))
    colours = [APPROVED, RELEASED, ACTUAL]
    fig = go.Figure(
        go.Bar(
            x=[v / divisor for v in values],
            y=labels,
            orientation="h",
            marker_color=colours,
            text=[f"₦{v / divisor:,.1f}{suffix}" for v in values],
            textposition="outside",
            textfont=dict(size=12, color="#33413A"),
            hovertemplate="%{y}: ₦%{x:,.1f}" + suffix + "<extra></extra>",
            cliponaxis=False,
        )
    )
    style_fig(fig, height=height, show_legend=False, margin=dict(l=10, r=70, t=24, b=10))
    fig.update_xaxes(showgrid=True, gridcolor="#E9EDE5", showticklabels=False)
    fig.update_yaxes(showgrid=False, autorange="reversed")
    fig.update_layout(bargap=0.42)
    fig.update_xaxes(range=[0, max(values) / divisor * 1.28])
    return fig


def gap_trend(df: pd.DataFrame, height: int = 340) -> go.Figure:
    values = df["execution_gap"]
    divisor, suffix = _money_scale(values)
    fig = go.Figure(
        go.Bar(
            x=df["year"],
            y=values / divisor,
            marker_color=GAP,
            name="Execution gap",
            hovertemplate="%{x}: ₦%{y:,.1f}" + suffix + "<extra></extra>",
        )
    )
    style_fig(fig, height=height, show_legend=False)
    fig.update_yaxes(tickprefix="₦", ticksuffix=suffix, tickformat=",.0f")
    fig.update_xaxes(dtick=1)
    return fig


def class_execution(df: pd.DataFrame, height: int = 330) -> go.Figure:
    """df: year, economic_class, approved/actual/rates for a single year."""
    order = ["Personnel", "Overhead", "Capital"]
    data = df.set_index("economic_class").reindex(order).reset_index()
    fig = go.Figure()
    fig.add_bar(
        x=data["economic_class"],
        y=data["approved_budget"] / 1e9,
        name="Approved",
        marker_color="#D9E5DC",
        hovertemplate="Approved<br>%{x}: ₦%{y:,.1f}bn<extra></extra>",
    )
    fig.add_bar(
        x=data["economic_class"],
        y=data["actual_expenditure"] / 1e9,
        name="Spent",
        marker_color=APPROVED,
        hovertemplate="Spent<br>%{x}: ₦%{y:,.1f}bn<extra></extra>",
    )
    style_fig(fig, height=height)
    fig.update_layout(barmode="group")
    fig.update_yaxes(tickprefix="₦", ticksuffix="bn", tickformat=",.1f")
    return fig


def mda_treemap(df: pd.DataFrame, height: int = 460) -> go.Figure:
    fig = px.treemap(
        df,
        path=[px.Constant("Federal health"), "mda", "programme"],
        values="actual_expenditure",
        color="actual_expenditure",
        color_continuous_scale=["#E8F3EC", "#B7DCC8", "#4E9C7B", "#0B6E4F"],
        custom_data=["mda", "programme"],
    )
    fig.update_traces(
        textinfo="label+percent parent",
        textfont=dict(size=12, family="Montserrat, sans-serif"),
        marker=dict(line=dict(width=1.5, color="#F7F7F2")),
        hovertemplate="<b>%{label}</b><br>Spent: ₦%{value:,.0f}<br>Share: %{percentParent:.1%}<extra></extra>",
    )
    fig.update_layout(
        height=height,
        margin=dict(l=4, r=4, t=8, b=4),
        paper_bgcolor="rgba(0,0,0,0)",
        coloraxis_showscale=False,
        font=dict(family="Montserrat, sans-serif", color="#182620"),
    )
    return fig


def composition(df: pd.DataFrame, height: int = 350) -> go.Figure:
    """df: year, economic_class, actual_expenditure -> 100% stacked bars."""
    pivot = df.pivot_table(
        index="year", columns="economic_class", values="actual_expenditure", aggfunc="sum"
    ).fillna(0)
    order = [c for c in ["Personnel", "Overhead", "Capital"] if c in pivot.columns]
    pivot = pivot[order]
    shares = pivot.div(pivot.sum(axis=1), axis=0) * 100
    colours = {"Personnel": C["slate"], "Overhead": C["gold"], "Capital": APPROVED}

    fig = go.Figure()
    for cls in order:
        fig.add_bar(
            x=shares.index,
            y=shares[cls],
            name=cls,
            marker_color=colours.get(cls, C["green_light"]),
            hovertemplate="%{x} " + cls + ": %{y:.1f}%<extra></extra>",
        )
    style_fig(fig, height=height)
    fig.update_layout(barmode="stack", bargap=0.35)
    fig.update_yaxes(ticksuffix="%", range=[0, 100], dtick=25)
    fig.update_xaxes(dtick=1)
    return fig


MAP_SCALE = ["#DCEDE3", "#A8D5BE", "#6FBC98", "#2E9E78", "#0B6E4F"]


def _state_rings(geojson: dict) -> dict[str, list[list[list[float]]]]:
    """Exterior rings per state, keyed by state name."""
    shapes: dict[str, list[list[list[float]]]] = {}
    for feature in geojson.get("features", []):
        props = feature.get("properties") or {}
        name = props.get("state") or props.get("shapeName")
        geometry = feature.get("geometry") or {}
        if not name or not geometry:
            continue
        if geometry.get("type") == "Polygon":
            polygons = [geometry.get("coordinates", [])]
        else:
            polygons = geometry.get("coordinates", [])
        rings = [polygon[0] for polygon in polygons if polygon]
        if rings:
            shapes[name] = rings
    return shapes


def state_choropleth(df: pd.DataFrame, geojson: dict, height: int = 500) -> go.Figure:
    """State-level per-capita map.

    Drawn as filled polygons on a plain axis rather than `px.choropleth`: current
    Plotly releases mis-project custom GeoJSON in the `geo` subplot (the map is
    rendered at world scale inside a frame rectangle), so the projection is done
    here explicitly instead. This also keeps the colour scale readable, since
    Lagos is several times the median and would otherwise flatten the ramp.
    """
    shapes = _state_rings(geojson)
    rows = {str(row["state"]): row for row in df.to_dict("records")}
    values = df["per_capita"].astype(float)
    low = float(values.quantile(0.05))
    high = float(values.quantile(0.95))
    span = max(high - low, 1.0)

    fig = go.Figure()
    for state, rings in shapes.items():
        row = rows.get(state)
        if row is None:
            continue
        per_capita = float(row["per_capita"])
        stop = min(max((per_capita - low) / span, 0.0), 1.0)
        fill = px.colors.sample_colorscale(MAP_SCALE, [stop])[0]
        tip = (
            f"<b>{state}</b><br>"
            f"Spent per person: ₦{per_capita:,.0f}<br>"
            f"Approved: ₦{float(row['approved_budget']):,.0f}<br>"
            f"Spent: ₦{float(row['actual_expenditure']):,.0f}<br>"
            f"Execution: {float(row['execution_rate']):.1f}%<br>"
            f"Population: {float(row['population']):,.0f}"
        )
        for ring in rings:
            lons = [point[0] for point in ring]
            lats = [point[1] for point in ring]
            fig.add_trace(
                go.Scatter(
                    x=lons + [lons[0]],
                    y=lats + [lats[0]],
                    fill="toself",
                    mode="lines",
                    line=dict(color="#FFFFFF", width=0.8),
                    fillcolor=fill,
                    name=state,
                    text=tip,
                    hovertemplate="%{text}<extra></extra>",
                    hoveron="fills",
                    showlegend=False,
                )
            )

    fig.add_trace(
        go.Scatter(
            x=[None],
            y=[None],
            mode="markers",
            marker=dict(
                colorscale=MAP_SCALE,
                cmin=low,
                cmax=high,
                color=[low],
                size=0,
                showscale=True,
                colorbar=dict(
                    title=dict(text="₦ / person", font=dict(size=11)),
                    thickness=10,
                    len=0.62,
                    tickformat=",.0f",
                    outlinewidth=0,
                    x=1.0,
                    xpad=10,
                ),
            ),
            hoverinfo="skip",
            showlegend=False,
        )
    )

    fig.update_layout(
        height=height,
        margin=dict(l=0, r=0, t=0, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Montserrat, sans-serif", size=11),
        hoverlabel=dict(font=dict(family="Montserrat, sans-serif", size=11), namelength=0),
    )
    fig.update_xaxes(visible=False, fixedrange=True)
    fig.update_yaxes(visible=False, fixedrange=True, scaleanchor="x", scaleratio=1)
    return fig


def state_rank_chart(df: pd.DataFrame, top_n: int = 10, height: int = 420) -> go.Figure:
    ranked = df.sort_values("per_capita")
    low = ranked.head(top_n)
    high = ranked.tail(top_n).sort_values("per_capita", ascending=True)
    combined = pd.concat([high, low])
    colours = [APPROVED if v >= ranked["per_capita"].median() else C["gold"] for v in combined["per_capita"]]
    fig = go.Figure(
        go.Bar(
            x=combined["per_capita"],
            y=combined["state"],
            orientation="h",
            marker_color=colours,
            text=[f"₦{v:,.0f}" for v in combined["per_capita"]],
            textposition="outside",
            textfont=dict(size=10, color="#46564E"),
            hovertemplate="%{y}: ₦%{x:,.0f} per person<extra></extra>",
            cliponaxis=False,
        )
    )
    style_fig(fig, height=height, show_legend=False, margin=dict(l=10, r=70, t=10, b=10))
    fig.update_xaxes(tickprefix="₦", tickformat=",.0f", showgrid=True, gridcolor="#E9EDE5")
    fig.update_yaxes(showgrid=False)
    return fig


def state_scatter(df: pd.DataFrame, height: int = 430) -> go.Figure:
    fig = px.scatter(
        df,
        x="health_share",
        y="per_capita",
        size="population",
        color="zone",
        color_discrete_map=config.ZONE_COLORS,
        hover_name="state",
        hover_data={
            "health_share": ":.1f",
            "per_capita": ":,.0f",
            "execution_rate": ":.1f",
            "population": ":,.0f",
        },
        labels={
            "health_share": "Health share of state budget (%)",
            "per_capita": "Health spending per person (₦)",
            "zone": "Geopolitical zone",
            "execution_rate": "Execution (%)",
            "population": "Population",
        },
        size_max=38,
    )
    style_fig(fig, height=height, hovermode="closest")
    fig.update_xaxes(ticksuffix="%", showgrid=True, gridcolor="#E9EDE5")
    fig.update_yaxes(tickprefix="₦", tickformat=",.0f")
    fig.update_traces(marker=dict(line=dict(width=1, color="white"), opacity=0.88))
    return fig


def percapita_comparison(fed: pd.DataFrame, states: pd.DataFrame, height: int = 340) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=fed["year"],
            y=fed["per_capita"],
            mode="lines+markers",
            name="Federal (per person)",
            line=dict(color=APPROVED, width=2.8),
            marker=dict(size=6),
            hovertemplate="Federal %{x}: ₦%{y:,.0f}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=states["year"],
            y=states["per_capita"],
            mode="lines+markers",
            name="State average (per person)",
            line=dict(color=C["gold"], width=2.8, dash="dot"),
            marker=dict(size=6),
            hovertemplate="States %{x}: ₦%{y:,.0f}<extra></extra>",
        )
    )
    style_fig(fig, height=height)
    fig.update_yaxes(tickprefix="₦", tickformat=",.0f")
    fig.update_xaxes(dtick=1)
    return fig


def nominal_real(df: pd.DataFrame, base_year: int, height: int = 370) -> go.Figure:
    values = pd.concat([df["approved_budget"], df["real_approved_budget"]])
    divisor, suffix = _money_scale(values)
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=df["year"],
            y=df["approved_budget"] / divisor,
            mode="lines+markers",
            name="Nominal approved",
            line=dict(color=APPROVED, width=2.6),
            marker=dict(size=6),
            hovertemplate="Nominal %{x}: ₦%{y:,.1f}" + suffix + "<extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df["year"],
            y=df["real_approved_budget"] / divisor,
            mode="lines+markers",
            name=f"Real (₦{base_year})",
            line=dict(color=C["gold"], width=2.6, dash="dash"),
            marker=dict(size=6),
            hovertemplate="Real %{x}: ₦%{y:,.1f}" + suffix + "<extra></extra>",
        )
    )
    style_fig(fig, height=height)
    fig.update_yaxes(tickprefix="₦", ticksuffix=suffix, tickformat=",.0f")
    fig.update_xaxes(dtick=1)
    return fig


def benchmark_bar(
    df: pd.DataFrame,
    value_col: str,
    title: str,
    suffix: str = "",
    target: float | None = None,
    height: int = 460,
) -> go.Figure:
    data = df.dropna(subset=[value_col]).sort_values(value_col)
    colours = [APPROVED if c == "Nigeria" else C["gold"] for c in data["country"]]
    fig = go.Figure(
        go.Bar(
            x=data[value_col],
            y=data["country"],
            orientation="h",
            marker_color=colours,
            text=[f"{v:,.1f}{suffix}" for v in data[value_col]],
            textposition="outside",
            textfont=dict(size=10, color="#46564E"),
            hovertemplate="%{y}: %{x:,.1f}" + suffix + "<extra></extra>",
            cliponaxis=False,
        )
    )
    if target is not None:
        fig.add_vline(
            x=target,
            line_dash="dot",
            line_color=C["gold"],
            line_width=1.6,
            annotation_text=f"Abuja {target:.0f}%",
            annotation_position="top",
            annotation_font=dict(size=10, color="#8A6A1C"),
        )
    style_fig(fig, height=height, show_legend=False, margin=dict(l=10, r=60, t=26, b=10))
    fig.update_xaxes(showgrid=True, gridcolor="#E9EDE5", tickformat=",.1f", ticksuffix=suffix)
    fig.update_yaxes(showgrid=False)
    return fig


def benchmark_scatter(df: pd.DataFrame, height: int = 420) -> go.Figure:
    fig = px.scatter(
        df,
        x="gghe_pc_usd",
        y="oop_che",
        color="region",
        hover_name="country",
        hover_data={"gghe_pc_usd": ":,.1f", "oop_che": ":.1f", "gghe_gge": ":.1f"},
        labels={
            "gghe_pc_usd": "Government health spending per person (US$)",
            "oop_che": "Out-of-pocket share of health spending (%)",
            "region": "Region",
        },
        color_discrete_sequence=config.CHART_SEQUENCE,
        size_max=14,
    )
    nigeria = df[df["country"] == "Nigeria"]
    fig.add_trace(
        go.Scatter(
            x=nigeria["gghe_pc_usd"],
            y=nigeria["oop_che"],
            mode="markers+text",
            marker=dict(size=17, color=APPROVED, symbol="diamond", line=dict(width=2, color="white")),
            text=["Nigeria"],
            textposition="top center",
            textfont=dict(size=11, color=APPROVED),
            name="Nigeria",
            hovertemplate="Nigeria<br>US$%{x:,.1f} per person<br>OOP %{y:.1f}%<extra></extra>",
        )
    )
    style_fig(fig, height=height, hovermode="closest")
    fig.update_xaxes(type="log", showgrid=True, gridcolor="#E9EDE5", tickprefix="$")
    fig.update_yaxes(ticksuffix="%")
    fig.update_traces(selector=dict(mode="markers"), marker=dict(size=10, line=dict(width=1, color="white"), opacity=0.85))
    return fig


def nigeria_vs_peers(df: pd.DataFrame, value_col: str, suffix: str = "%", target: float | None = None, height: int = 340) -> go.Figure:
    """df: year, country, value. Plots Nigeria against peer median/range."""
    nigeria = df[df["country"] == "Nigeria"].sort_values("year")
    peers = df[df["country"] != "Nigeria"]
    grouped = peers.groupby("year")[value_col]
    median = grouped.median()
    p25 = grouped.quantile(0.25)
    p75 = grouped.quantile(0.75)

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=p75.index,
            y=p75,
            mode="lines",
            line=dict(width=0),
            showlegend=False,
            hoverinfo="skip",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=p25.index,
            y=p25,
            mode="lines",
            fill="tonexty",
            fillcolor="rgba(200,146,42,0.13)",
            line=dict(width=0),
            name="Peer interquartile range",
            hoverinfo="skip",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=median.index,
            y=median,
            mode="lines",
            name="Peer median",
            line=dict(color=C["gold"], width=2, dash="dot"),
            hovertemplate="%{x}: %{y:.1f}" + suffix + "<extra>Peer median</extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=nigeria["year"],
            y=nigeria[value_col],
            mode="lines+markers",
            name="Nigeria",
            line=dict(color=APPROVED, width=3),
            marker=dict(size=7),
            hovertemplate="Nigeria %{x}: %{y:.1f}" + suffix + "<extra></extra>",
        )
    )
    if target is not None:
        fig.add_hline(y=target, line_dash="dot", line_color="#9AA8A0", line_width=1,
                      annotation_text=f"{target:.0f}% target", annotation_position="top left",
                      annotation_font=dict(size=10, color="#6B7A72"))
    style_fig(fig, height=height)
    fig.update_yaxes(ticksuffix=suffix)
    return fig
