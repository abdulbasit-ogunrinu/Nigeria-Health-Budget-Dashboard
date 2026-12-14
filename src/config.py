"""Shared configuration, paths and visual constants."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data" / "processed"
RAW_DIR = ROOT / "data" / "raw"

FEDERAL_FILE = DATA_DIR / "federal_health_budget.csv"
STATE_FILE = DATA_DIR / "state_health_budget.csv"
TOTALS_FILE = DATA_DIR / "government_budgets.csv"
POPULATION_FILE = DATA_DIR / "population.csv"
CPI_FILE = DATA_DIR / "cpi_nigeria.csv"
GHED_FILE = DATA_DIR / "ghed_africa.csv"
COUNTRY_META_FILE = DATA_DIR / "country_meta.csv"
GEOJSON_FILE = RAW_DIR / "nigeria_states.geojson"

# Visual identity: deep forest green, brass accent, warm paper background.
COLORS = {
    "ink": "#182620",
    "muted": "#5B6B63",
    "green": "#0B6E4F",
    "green_dark": "#084C37",
    "green_light": "#2E9E78",
    "mint": "#DCEFE5",
    "gold": "#C8922A",
    "gold_light": "#F3E3BE",
    "clay": "#B85C3E",
    "slate": "#4B5D66",
    "grid": "#E4E8E2",
    "paper": "#F7F7F2",
    "white": "#FFFFFF",
}
CHART_SEQUENCE = [
    COLORS["green"],
    COLORS["gold"],
    COLORS["slate"],
    COLORS["clay"],
    COLORS["green_light"],
    "#8C6BB1",
]

ZONE_COLORS = {
    "North Central": "#0B6E4F",
    "North East": "#C8922A",
    "North West": "#B85C3E",
    "South East": "#4B5D66",
    "South South": "#2E9E78",
    "South West": "#8C6BB1",
}

ABUJA_TARGET = 15.0  # Abuja Declaration: 15% of total government expenditure
DEFAULT_PEERS = [
    "Nigeria",
    "Ghana",
    "Kenya",
    "South Africa",
    "Rwanda",
    "Ethiopia",
    "Senegal",
    "Tanzania",
    "Egypt",
    "Morocco",
]
DATA_VERSION = "1.0"
DATA_UPDATED = "December 2026"
