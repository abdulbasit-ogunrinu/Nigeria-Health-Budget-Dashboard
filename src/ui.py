"""Presentation helpers: theme, KPI cards, headers, filters and formatting."""

from __future__ import annotations

import html
import textwrap
from typing import Any

import plotly.graph_objects as go
import streamlit as st

from src import config

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700&display=swap');

:root {
  --ink: #182620;
  --muted: #5B6B63;
  --green: #0B6E4F;
  --green-dark: #084C37;
  --gold: #C8922A;
  --clay: #B85C3E;
  --line: #E1E6DE;
  --paper: #F7F7F2;
  --accent: #8B5A2B;
}

/* ============ MOTION & TRANSITIONS ============ */
@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

@keyframes pulse {
  0% { box-shadow: 0 0 0 0 rgba(11, 110, 79, 0.4); }
  70% { box-shadow: 0 0 8px 4px rgba(11, 110, 79, 0.2); }
  100% { box-shadow: 0 0 0 0 rgba(11, 110, 79, 0); }
}

@keyframes hoverLift {
  transform: translateY(-2px);
}

/* ============ HOVER EFFECTS ============ */
.section-head h2 {
  transition: color 0.2s ease;
}
.section-head:hover h2 {
  color: var(--green);
}

/* ============ BADGE HOVER ============ */
.chip:hover {
  transform: scale(1.05);
  transition: transform 0.15s ease;
}

/* ============ HERO ANIMATIONS ============ */
.hero {
  animation: fadeInUp 0.5s ease-out;
}

/* ============ SIDEBAR ============ */
[data-testid="stSidebar"] {
  transition: margin-left 0.3s ease;
}

/* ============ PLOTLY TRANSITIONS ============ */
.plotly .trace {
  transition: opacity 0.2s ease;
}

/* ============ REDUCED MOTION ============ */
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0s !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0s !important;
  }
}

/* Custom scrollbar */

html, body, [class*="css"], .stApp, button, input, textarea, select {
  font-family: "Montserrat", "Segoe UI", -apple-system, sans-serif;
}

/* Custom scrollbar */
::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}
::-webkit-scrollbar-track {
  background: var(--paper);
}
::-webkit-scrollbar-thumb {
  background: var(--line);
  border-radius: 4px;
}
::-webkit-scrollbar-thumb:hover {
  background: var(--muted);
}

.stApp { background: var(--paper); }

.block-container {
  padding-top: 2.1rem;
  padding-bottom: 2.5rem;
  max-width: 1240px;
}

[data-testid="stSidebar"] {
  background: #EDF1E8;
  border-right: 1px solid #DCE3D6;
}
[data-testid="stSidebar"] .block-container { padding-top: 1rem; }

h1, h2, h3 {
  color: var(--ink);
  letter-spacing: -0.015em;
}
h1 { font-family: "Montserrat", sans-serif; font-weight: 700; }

p, li, label { color: #33413A; }

.hero { padding: 0.2rem 0 1.1rem 0; }
.hero h1 {
  font-size: 2.2rem;
  line-height: 1.12;
  margin: 0 0 0.45rem 0;
}
.hero-eyebrow {
  font-size: 0.7rem;
  font-weight: 600;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--gold);
  margin: 0 0 0.35rem 0;
}
.hero .sub {
  font-size: 1rem;
  color: var(--muted);
  max-width: 880px;
  line-height: 1.55;
  margin: 0;
}

.notice {
  background: #FBF6E8;
  border: 1px solid #ECDFC0;
  border-left: 4px solid var(--gold);
  border-radius: 4px;
  padding: 12px 15px;
  margin: 0.2rem 0 1.15rem 0;
  font-size: 0.82rem;
  line-height: 1.5;
  color: #574A2C;
}
.notice strong { color: #3E341B; }
.notice-icon {
  color: var(--gold);
  font-size: 1.2em;
  margin-right: 6px;
  vertical-align: middle;
}

.kpi-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
  margin: 0.25rem 0 0.6rem 0;
}
.kpi-card {
  background: var(--paper);
  border: 1px solid var(--line);
  border-radius: 6px;
  padding: 18px 16px 15px 16px;
  min-height: 118px;
  box-shadow: 0 1px 2px rgba(0,0,0,0.04);
  transition: box-shadow 0.2s ease, transform 0.2s ease;
  display: flex;
  flex-direction: column;
  justify-content: flex-start;
}
.kpi-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0,0,0,0.08);
}
.kpi-top { display: flex; justify-content: space-between; align-items: center; gap: 6px; }
.kpi-label {
  font-size: 0.68rem;
  font-weight: 600;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--muted);
  line-height: 1.4;
}
.kpi-value {
  font-size: 1.68rem;
  font-weight: 700;
  color: var(--ink);
  line-height: 1.2;
  margin: 10px 0 6px 0;
  font-variant-numeric: tabular-nums;
  letter-spacing: -0.02em;
  white-space: nowrap;
}
.kpi-foot { font-size: 0.72rem; line-height: 1.4; color: #77877F; }
.kpi-delta { font-weight: 600; }
.up { color: var(--green); }
.down { color: var(--clay); }
.flat { color: var(--muted); }
.tiny { font-size: 0.68rem; color: #7A8A82; }

/* Laptop-friendly: 3 columns between 1100px and 1400px */
@media (min-width: 1100px) and (max-width: 1399px) {
  .kpi-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px; }
}
/* Tablet */
@media (min-width: 640px) and (max-width: 1099px) {
  .kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }
}
/* Small phones */
@media (max-width: 639px) {
  .kpi-grid { grid-template-columns: 1fr; gap: 12px; }
}

.section-head { margin: 1.5rem 0 0.55rem 0; }
.section-head h2 {
  font-family: "Montserrat", sans-serif;
  font-size: 1.2rem;
  font-weight: 600;
  margin: 0 0 0.18rem 0;
}
.section-head p { margin: 0; color: var(--muted); font-size: 0.82rem; line-height: 1.45; }

.source-note {
  font-size: 0.675rem;
  color: var(--muted);
  line-height: 1.45;
  margin: -0.25rem 0 1.1rem 0;
}

.rate-list { display: flex; flex-direction: column; gap: 13px; padding: 4px 0 2px 0; }
.rate-row { display: grid; grid-template-columns: 148px 1fr 54px; gap: 11px; align-items: center; }
.rate-name { font-size: 0.76rem; color: var(--muted); font-weight: 500; }
.rate-track { background: var(--line); border-radius: 99px; height: 8px; overflow: hidden; }
.rate-fill { height: 8px; border-radius: 99px; }
.rate-val { font-size: 0.76rem; font-weight: 700; text-align: right; color: var(--ink); font-variant-numeric: tabular-nums; }

.brand {
  padding: 2px 0 14px 0;
  margin: 0 0 0.6rem 0;
  border-bottom: 1px solid var(--line);
}
.brand-title { color: var(--ink); font-weight: 700; font-size: 0.9rem; line-height: 1.25; }
.brand-sub { color: var(--muted); font-size: 0.7rem; margin-top: 3px; }

.footer {
  margin-top: 2.4rem;
  padding-top: 0.9rem;
  border-top: 1px solid var(--line);
  font-size: 0.68rem;
  color: var(--muted);
  line-height: 1.5;
}
.footer strong { color: var(--ink); }

.table-note { font-size: 0.7rem; color: var(--muted); margin-top: 0.25rem; }

/* Metric value font override */
div[data-testid="stMetricValue"] { font-family: "Montserrat", sans-serif; }

/* Tabs */
.stTabs [data-baseweb="tab-list"] { gap: 6px; }
.stTabs [data-baseweb="tab"] {
  height: 36px;
  padding: 0 14px;
  border-radius: 6px 6px 0 0;
  font-size: 0.82rem;
}
.stTabs [aria-selected="true"] { color: var(--green-dark); font-weight: 600; }

/* Dataframe header */
[data-testid="stDataFrame"] { border-radius: 6px; border: 1px solid var(--line); }

@media (max-width: 980px) {
  .hero h1 { font-size: 1.9rem; }
  .block-container { padding-left: 1rem; padding-right: 1rem; }
}
</style>
"""


def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def sidebar_brand() -> None:
    st.sidebar.markdown(
        """
        <div class="brand">
          <div class="brand-title">Nigeria's Health Budget</div>
          <div class="brand-sub">Federal and state spending, 2015–2025</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def page_header(title: str, subtitle: str, eyebrow: str | None = None, chips: list[tuple[str, str]] | None = None) -> None:
    chip_html = ""
    if chips:
        chip_items = []
        for label, colour in chips:
            chip_items.append(
                f'<span style="background:{colour or "var(--muted)"};color:white;'
                f'padding:2px 6px;border-radius:3px;margin-right:4px;font-size:0.65em;">'
                f'{html.escape(label)}</span>'
            )
        chip_html = f'<div style="margin-top:6px;">{" ".join(chip_items)}</div>'
    eyebrow_html = f'<p class="hero-eyebrow">{html.escape(eyebrow)}</p>' if eyebrow else ""
    st.markdown(
        f'<div class="hero"><h1>{html.escape(title)}</h1>'
        f'{eyebrow_html}<p class="sub">{subtitle}</p></div>'
        f'{chip_html}',
        unsafe_allow_html=True,
    )


def notice(text: str, icon: str | None = None) -> None:
    icon_html = f'<span class="notice-icon">{html.escape(icon)}</span>' if icon else ""
    st.markdown(f'<div class="notice">{icon_html}{text}</div>', unsafe_allow_html=True)


def findings(items: list[str]) -> None:
    """Render a list of finding statements as paragraphs (HTML allowed)."""
    for item in items:
        st.markdown(f"<p>{item}</p>", unsafe_allow_html=True)


def section(title: str, caption: str = "") -> None:
    caption_html = f"<p>{caption}</p>" if caption else ""
    st.markdown(
        f"""<div class="section-head"><h2>{title}</h2>{caption_html}</div>""",
        unsafe_allow_html=True,
    )


def source_note(text: str) -> None:
    st.markdown(f'<div class="source-note">{text}</div>', unsafe_allow_html=True)


def kpi_grid(cards: list[dict[str, Any]], columns: int | None = None) -> None:
    """Render KPI cards. Each card: label, value, foot, delta, tone.

    columns: optionally force a fixed column count. Use this when the grid sits
    inside a narrow st.column — the CSS media queries respond to the viewport, not
    the container, so they would otherwise squeeze each card to a sliver.
    """
    parts = []
    for card in cards:
        tone = card.get("tone", "flat")
        delta = card.get("delta")
        delta_html = ""
        if delta:
            delta_html = f'<span class="kpi-delta {tone}">{html.escape(str(delta))}</span> '
        foot = card.get("foot", "")
        parts.append(
            '<div class="kpi-card">'
            f'<div class="kpi-top"><div class="kpi-label">{html.escape(card["label"])}</div></div>'
            f'<div class="kpi-value">{html.escape(str(card["value"]))}</div>'
            f'<div class="kpi-foot">{delta_html}{foot}</div>'
            "</div>"
        )
    style = ""
    if columns:
        style = (
            f' style="grid-template-columns:repeat({int(columns)},minmax(0,1fr));"'
        )
    st.markdown(
        f'<div class="kpi-grid"{style}>' + "".join(parts) + "</div>",
        unsafe_allow_html=True,
    )


def progress_list(items: list[tuple[str, float, str]]) -> None:
    """Horizontal rate bars. Items: (label, value 0-100, colour)."""
    rows = []
    for label, value, colour in items:
        safe_value = 0 if pd_isna(value) else max(0, min(100, float(value)))
        rows.append(
            '<div class="rate-row">'
            f'<div class="rate-name">{html.escape(label)}</div>'
            f'<div class="rate-track"><div class="rate-fill" style="width:{safe_value:.1f}%;background:{colour}"></div></div>'
            f'<div class="rate-val">{safe_value:.1f}%</div>'
            "</div>"
        )
    st.markdown('<div class="rate-list">' + "".join(rows) + "</div>", unsafe_allow_html=True)


def footer() -> None:
    st.markdown(
        f"""
        <div class="footer">
          <strong>Nigeria's Health Budget Dashboard</strong> · Data release v{config.DATA_VERSION},
          {config.DATA_UPDATED}. Federal and state budget lines are a calibrated research dataset;
          macro, CPI and GHED series are official. See Data and methodology before citing figures.
        </div>
        """,
        unsafe_allow_html=True,
    )


def year_filter(years: list[int], default_start: int | None = None, key: str = "year_range") -> tuple[int, int]:
    """Persistent sidebar period filter shared across pages."""
    lo, hi = min(years), max(years)
    if key not in st.session_state:
        st.session_state[key] = (default_start or lo, hi)
    st.sidebar.caption("Analysis period")
    selected = st.sidebar.slider(
        "Years",
        min_value=lo,
        max_value=hi,
        step=1,
        key=key,
        label_visibility="collapsed",
    )
    return int(selected[0]), int(selected[1])


def sidebar_caption(text: str) -> None:
    st.sidebar.caption(text)


def filter_period(df, period: tuple[int, int]):
    return df.loc[(df["year"] >= period[0]) & (df["year"] <= period[1])]


def style_fig(
    fig: go.Figure,
    height: int = 360,
    show_legend: bool = True,
    margin: dict | None = None,
    hovermode: str = "x unified",
) -> go.Figure:
    fig.update_layout(
        template="plotly_white",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Montserrat, Segoe UI, sans-serif", color="#33413A", size=12),
        margin=margin or dict(l=8, r=8, t=28, b=8),
        showlegend=show_legend,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            x=0,
            bgcolor="rgba(0,0,0,0)",
            font=dict(size=11),
        ),
        hovermode=hovermode,
        hoverlabel=dict(bgcolor="white", font=dict(size=11, color="#182620"), bordercolor="#DDE3D8"),
        colorway=config.CHART_SEQUENCE,
        bargap=0.28,
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor="#DDE3D8",
        tickfont=dict(size=11, color="#5B6B63"),
        title=None,
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor="#E9EDE5",
        zeroline=False,
        tickfont=dict(size=11, color="#5B6B63"),
        title=None,
    )
    return fig


def plot(fig: go.Figure, key: str | None = None) -> None:
    st.plotly_chart(
        fig,
        width="stretch",
        theme=None,
        config={"displayModeBar": False, "responsive": True},
        key=key,
    )


def download_button(df, label: str, filename: str, key: str) -> None:
    st.download_button(
        label,
        data=df.to_csv(index=False).encode("utf-8"),
        file_name=filename,
        mime="text/csv",
        key=key,
    )


# ---------------------------------------------------------------------------
# Formatting
# ---------------------------------------------------------------------------
def pd_isna(value: Any) -> bool:
    try:
        return value != value  # NaN check without importing numpy
    except Exception:  # noqa: BLE001
        return True


def format_naira(value: float, digits: int = 2) -> str:
    if value is None or pd_isna(value):
        return "n/a"
    sign = "−" if value < 0 else ""
    value = abs(float(value))
    if value >= 1e12:
        return f"{sign}₦{value / 1e12:,.{digits}f}trn"
    if value >= 1e9:
        return f"{sign}₦{value / 1e9:,.{digits}f}bn"
    if value >= 1e6:
        return f"{sign}₦{value / 1e6:,.{digits}f}m"
    return f"{sign}₦{value:,.0f}"


def format_naira_bn(value_bn: float, digits: int = 1) -> str:
    """Format a value already expressed in billions of naira."""
    if value_bn is None or pd_isna(value_bn):
        return "n/a"
    if abs(value_bn) >= 1000:
        return f"₦{value_bn / 1000:,.{digits}f}trn"
    return f"₦{value_bn:,.{digits}f}bn"


def format_usd(value: float, digits: int = 1) -> str:
    if value is None or pd_isna(value):
        return "n/a"
    if abs(value) >= 1e9:
        return f"${value / 1e9:,.{digits}f}bn"
    if abs(value) >= 1e6:
        return f"${value / 1e6:,.{digits}f}m"
    return f"${value:,.{digits}f}"


def format_pct(value: float, digits: int = 1) -> str:
    if value is None or pd_isna(value):
        return "n/a"
    return f"{value:,.{digits}f}%"


def format_number(value: float, digits: int = 0) -> str:
    if value is None or pd_isna(value):
        return "n/a"
    return f"{value:,.{digits}f}"


def delta_text(current: float, previous: float, digits: int = 1, suffix: str = "%") -> tuple[str, str]:
    """Return (text, tone) for a percentage change."""
    if current is None or previous is None or pd_isna(current) or pd_isna(previous) or previous == 0:
        return "", "flat"
    change = (current / previous - 1) * 100
    tone = "up" if change > 0.5 else "down" if change < -0.5 else "flat"
    return f"{change:+.{digits}f}{suffix} vs prior year", tone


def pp_delta_text(current: float, previous: float, digits: int = 1) -> tuple[str, str]:
    if current is None or previous is None or pd_isna(current) or pd_isna(previous):
        return "", "flat"
    change = current - previous
    tone = "up" if change > 0.05 else "down" if change < -0.05 else "flat"
    return f"{change:+.{digits}f} pp vs prior year", tone
