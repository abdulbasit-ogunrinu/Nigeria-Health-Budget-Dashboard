"""
Fetch official macro and health-financing series used by the dashboard.

Sources
-------
World Bank World Development Indicators / WHO Global Health Expenditure Database
(GHED) mirror. The World Bank API is used because it exposes GHED-consistent
indicator definitions in machine-readable form.

Run:
    python scripts/fetch_worldbank.py

Outputs (data/processed):
    cpi_nigeria.csv          Annual CPI, 2010 = 100
    population_nigeria.csv   National population
    ghed_africa.csv          Long-format health-financing indicators for peers
    country_meta.csv         Country, region and income metadata

Outputs (data/raw):
    nigeria_states.geojson   geoBoundaries ADM1 state boundaries

Raw API responses are cached in data/raw/worldbank/ so the pipeline can be
re-run offline after the first successful download.
"""

from __future__ import annotations

import json
import pathlib
import sys
import time

import pandas as pd
import requests

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw" / "worldbank"
OUT = ROOT / "data" / "processed"
RAW.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)

START_YEAR = 2000
END_YEAR = 2025
API = "https://api.worldbank.org/v2"

# Indicator code -> (short name, human label)
INDICATORS = {
    "SH.XPD.GHED.GE.ZS": (
        "gghe_gge",
        "Domestic general government health expenditure (% of general government expenditure)",
    ),
    "SH.XPD.GHED.GD.ZS": (
        "gghe_gdp",
        "Domestic general government health expenditure (% of GDP)",
    ),
    "SH.XPD.GHED.PC.CD": (
        "gghe_pc_usd",
        "Domestic general government health expenditure per capita (current US$)",
    ),
    "SH.XPD.GHED.PP.CD": (
        "gghe_pc_ppp",
        "Domestic general government health expenditure per capita, PPP (current int'l $)",
    ),
    "SH.XPD.GHED.CH.ZS": (
        "gghe_che",
        "Domestic general government health expenditure (% of current health expenditure)",
    ),
    "SH.XPD.OOPC.CH.ZS": (
        "oop_che",
        "Out-of-pocket expenditure (% of current health expenditure)",
    ),
    "SH.XPD.CHEX.GD.ZS": (
        "che_gdp",
        "Current health expenditure (% of GDP)",
    ),
    "SH.XPD.CHEX.PC.CD": (
        "che_pc_usd",
        "Current health expenditure per capita (current US$)",
    ),
    "SH.XPD.EHEX.CH.ZS": (
        "external_che",
        "External health expenditure (% of current health expenditure)",
    ),
    "SP.POP.TOTL": ("population", "Population, total"),
}

# Countries used for the peer benchmark. Region labels follow the African
# Union's five-region convention.
COUNTRIES = {
    "NGA": ("Nigeria", "West"),
    "GHA": ("Ghana", "West"),
    "SEN": ("Senegal", "West"),
    "CIV": ("Côte d'Ivoire", "West"),
    "CMR": ("Cameroon", "Central"),
    "BEN": ("Benin", "West"),
    "BFA": ("Burkina Faso", "West"),
    "MLI": ("Mali", "West"),
    "NER": ("Niger", "West"),
    "TCD": ("Chad", "Central"),
    "GMB": ("Gambia", "West"),
    "SLE": ("Sierra Leone", "West"),
    "LBR": ("Liberia", "West"),
    "TGO": ("Togo", "West"),
    "GIN": ("Guinea", "West"),
    "MRT": ("Mauritania", "West"),
    "CPV": ("Cabo Verde", "West"),
    "KEN": ("Kenya", "East"),
    "ETH": ("Ethiopia", "East"),
    "TZA": ("Tanzania", "East"),
    "UGA": ("Uganda", "East"),
    "RWA": ("Rwanda", "East"),
    "BDI": ("Burundi", "East"),
    "SSD": ("South Sudan", "East"),
    "SDN": ("Sudan", "North"),
    "EGY": ("Egypt", "North"),
    "MAR": ("Morocco", "North"),
    "DZA": ("Algeria", "North"),
    "TUN": ("Tunisia", "North"),
    "LBY": ("Libya", "North"),
    "ZAF": ("South Africa", "Southern"),
    "ZMB": ("Zambia", "Southern"),
    "MWI": ("Malawi", "Southern"),
    "MOZ": ("Mozambique", "Southern"),
    "AGO": ("Angola", "Southern"),
    "BWA": ("Botswana", "Southern"),
    "NAM": ("Namibia", "Southern"),
    "LSO": ("Lesotho", "Southern"),
    "SWZ": ("Eswatini", "Southern"),
    "ZWE": ("Zimbabwe", "Southern"),
    "MDG": ("Madagascar", "Southern"),
    "MUS": ("Mauritius", "Southern"),
    "SYC": ("Seychelles", "Southern"),
    "COD": ("DR Congo", "Central"),
    "GAB": ("Gabon", "Central"),
    "STP": ("São Tomé and Príncipe", "Central"),
}


def fetch_json(url: str, params: dict, retries: int = 4) -> dict:
    """GET with backoff. The World Bank API is occasionally slow."""
    last_error: Exception | None = None
    for attempt in range(retries):
        try:
            response = requests.get(url, params=params, timeout=90)
            response.raise_for_status()
            return response.json()
        except Exception as exc:  # noqa: BLE001 - network layer, retry everything
            last_error = exc
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"Failed to fetch {url}: {last_error}")


def fetch_indicator(code: str, countries: list[str]) -> list[dict]:
    """Return tidy rows for one indicator across several countries."""
    cache = RAW / f"{code}_{len(countries)}countries.json"
    if cache.exists():
        payload = json.loads(cache.read_text(encoding="utf-8"))
    else:
        url = f"{API}/country/{';'.join(countries)}/indicator/{code}"
        payload = fetch_json(
            url,
            {
                "format": "json",
                "per_page": 20000,
                "date": f"{START_YEAR}:{END_YEAR}",
            },
        )
        cache.write_text(json.dumps(payload), encoding="utf-8")
        time.sleep(0.4)

    if not isinstance(payload, list) or len(payload) < 2 or payload[1] is None:
        return []

    rows: list[dict] = []
    label = INDICATORS[code][1]
    for item in payload[1]:
        if item.get("value") is None:
            continue
        iso3 = item.get("countryiso3code") or item.get("country", {}).get("id")
        rows.append(
            {
                "iso3": iso3,
                "country": COUNTRIES.get(iso3, (item.get("country", {}).get("value"), ""))[0],
                "year": int(item["date"]),
                "indicator_code": code,
                "indicator": label,
                "value": float(item["value"]),
            }
        )
    return rows


def fetch_geojson() -> None:
    """Download Nigeria ADM1 boundaries from geoBoundaries (CC BY 4.0)."""
    target = ROOT / "data" / "raw" / "nigeria_states.geojson"
    if target.exists():
        print("GeoJSON already present -> data/raw/nigeria_states.geojson")
        return
    meta = fetch_json("https://www.geoboundaries.org/api/current/gbOpen/NGA/ADM1/", {})
    url = meta.get("simplifiedGeometryGeoJSON") or meta.get("gjDownloadURL")
    if not url:
        raise RuntimeError("geoBoundaries response did not include a GeoJSON URL")
    response = requests.get(url, timeout=120)
    response.raise_for_status()
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(response.content)
    print(f"Wrote {len(response.content):,} bytes -> data/raw/nigeria_states.geojson")


def main() -> int:
    all_rows: list[dict] = []
    codes = list(COUNTRIES)
    for code, (short, label) in INDICATORS.items():
        print(f"Fetching {short:<12} {code}")
        all_rows.extend(fetch_indicator(code, codes))

    ghed = pd.DataFrame(all_rows)
    ghed = ghed.drop_duplicates(subset=["iso3", "year", "indicator_code"])
    ghed = ghed.sort_values(["country", "year", "indicator_code"]).reset_index(drop=True)
    ghed["source"] = "World Bank WDI / WHO GHED"
    ghed.to_csv(OUT / "ghed_africa.csv", index=False)
    print(f"Wrote {len(ghed):,} indicator rows -> data/processed/ghed_africa.csv")

    # National CPI and population for Nigeria (used for deflation and per-capita)
    def nigeria_series(code: str, column: str, filename: str) -> pd.DataFrame:
        cache = RAW / f"{code}_NGA.json"
        if cache.exists():
            payload = json.loads(cache.read_text(encoding="utf-8"))
        else:
            payload = fetch_json(
                f"{API}/country/NGA/indicator/{code}",
                {"format": "json", "per_page": 2000, "date": f"{START_YEAR}:{END_YEAR}"},
            )
            cache.write_text(json.dumps(payload), encoding="utf-8")
        rows = [
            {"year": int(i["date"]), column: float(i["value"])}
            for i in payload[1]
            if i.get("value") is not None
        ]
        frame = pd.DataFrame(rows).sort_values("year")
        frame["source"] = "World Bank WDI (NBS CPI)" if code == "FP.CPI.TOTL" else "World Bank WDI"
        frame["data_status"] = "official"
        frame.to_csv(OUT / filename, index=False)
        print(f"Wrote {len(frame):,} rows -> data/processed/{filename}")
        return frame

    nigeria_series("FP.CPI.TOTL", "cpi", "cpi_nigeria.csv")
    nigeria_series("SP.POP.TOTL", "population", "population_nigeria.csv")

    meta = pd.DataFrame(
        [
            {
                "iso3": iso3,
                "country": name,
                "region": region,
                "is_benchmark_peer": iso3 != "NGA",
            }
            for iso3, (name, region) in COUNTRIES.items()
        ]
    ).sort_values("country")
    meta.to_csv(OUT / "country_meta.csv", index=False)
    print(f"Wrote {len(meta)} countries -> data/processed/country_meta.csv")

    fetch_geojson()
    return 0


if __name__ == "__main__":
    sys.exit(main())
