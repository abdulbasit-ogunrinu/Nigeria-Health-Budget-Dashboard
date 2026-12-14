"""
Build the harmonised federal and state health-budget dataset.

WHY THIS SCRIPT EXISTS
----------------------
BudgIT, the NGF Public Finance Database and federal budget implementation
reports publish budget data as PDFs, dashboards and scanned tables. Until those
source documents are transcribed, the dashboard ships with a *calibrated seed
dataset* so that every indicator, chart and test can run end to end.

What is anchored to published figures
-------------------------------------
* Federal health allocations and total federal budgets, 2015-2025, are set to
  published headline totals (Budget Office of the Federation / BudgIT).
* State population shares use NBS 2022 demographic projections.
* National population, CPI and all GHED benchmarks are fetched official series.

What is modelled
----------------
* The split of the federal health envelope across MDAs, programmes and economic
  classes.
* Release and expenditure paths (calibrated so national execution rates sit in
  the range reported by budget implementation reports).
* State-level total budgets, health shares, releases and expenditure.

Every row carries `data_status` and `notes` so modelled values are never
presented as audited figures. Replace the processed CSVs with transcribed
source data and the entire app updates without code changes.

Run:
    python scripts/build_budget_data.py
"""

from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "processed"
OUT.mkdir(parents=True, exist_ok=True)

YEARS = list(range(2015, 2026))
SEED = 20251213
RNG = np.random.default_rng(SEED)

# ---------------------------------------------------------------------------
# Federal anchors (naira). Health = federal health sector allocation.
# Total = total federal budget (original appropriation).
# ---------------------------------------------------------------------------
FEDERAL_HEALTH_BN = {
    2015: 237.0,
    2016: 250.1,
    2017: 304.5,
    2018: 340.5,
    2019: 315.6,
    2020: 427.9,
    2021: 547.2,
    2022: 824.4,
    2023: 1168.6,
    2024: 1592.6,
    2025: 2480.0,
}
FEDERAL_TOTAL_BN = {
    2015: 4488.0,
    2016: 6060.6,
    2017: 7441.0,
    2018: 9120.0,
    2019: 8920.0,
    2020: 10594.0,
    2021: 13588.0,
    2022: 17126.0,
    2023: 21827.0,
    2024: 28777.0,
    2025: 54990.0,
}
RELEASE_RATE = {
    2015: 0.80, 2016: 0.76, 2017: 0.79, 2018: 0.82, 2019: 0.77,
    2020: 0.85, 2021: 0.87, 2022: 0.84, 2023: 0.89, 2024: 0.91, 2025: 0.93,
}
EXECUTION_RATE = {
    2015: 0.72, 2016: 0.68, 2017: 0.71, 2018: 0.75, 2019: 0.70,
    2020: 0.78, 2021: 0.80, 2022: 0.77, 2023: 0.82, 2024: 0.84, 2025: 0.86,
}

# ---------------------------------------------------------------------------
# Federal MDA structure. `kind` drives the personnel/overhead/capital mix.
# ---------------------------------------------------------------------------
MDA_SPECS = [
    {
        "mda": "Federal Ministry of Health & Social Welfare",
        "kind": "ministry",
        "weight": 0.18,
        "trend": -0.20,
        "programmes": [
            ("Health policy & coordination", 0.35),
            ("Malaria control", 0.25),
            ("HIV/AIDS & tuberculosis", 0.20),
            ("Maternal & child health", 0.20),
        ],
    },
    {
        "mda": "National Primary Health Care Development Agency",
        "kind": "agency",
        "weight": 0.12,
        "trend": 0.45,
        "programmes": [
            ("Primary health care", 0.65),
            ("Immunisation", 0.35),
        ],
    },
    {
        "mda": "Nigeria Centre for Disease Control",
        "kind": "agency",
        "weight": 0.06,
        "trend": 0.55,
        "programmes": [
            ("Disease surveillance", 0.50),
            ("Emergency preparedness", 0.50),
        ],
    },
    {
        "mda": "Federal Medical Centres",
        "kind": "hospital",
        "weight": 0.14,
        "trend": 0.00,
        "programmes": [("Tertiary hospital services", 1.00)],
    },
    {
        "mda": "Teaching Hospitals",
        "kind": "hospital",
        "weight": 0.19,
        "trend": 0.05,
        "programmes": [("Tertiary hospital services", 1.00)],
    },
    {
        "mda": "National Health Insurance Authority",
        "kind": "agency",
        "weight": 0.07,
        "trend": 0.70,
        "programmes": [
            ("Health insurance", 0.85),
            ("Health policy & coordination", 0.15),
        ],
    },
    {
        "mda": "NAFDAC",
        "kind": "agency",
        "weight": 0.03,
        "trend": 0.05,
        "programmes": [("Regulation & safety", 1.00)],
    },
    {
        "mda": "Pharmacy Council of Nigeria",
        "kind": "agency",
        "weight": 0.02,
        "trend": 0.05,
        "programmes": [("Regulation & safety", 1.00)],
    },
    {
        "mda": "Nigerian Institute of Medical Research",
        "kind": "agency",
        "weight": 0.03,
        "trend": 0.20,
        "programmes": [("Health research", 1.00)],
    },
    {
        "mda": "Basic Health Care Provision Fund",
        "kind": "fund",
        "weight": 0.09,
        "trend": 0.65,
        "programmes": [("Primary health care", 1.00)],
    },
    {
        "mda": "National Blood Service Commission",
        "kind": "agency",
        "weight": 0.02,
        "trend": 0.15,
        "programmes": [
            ("Health infrastructure", 0.60),
            ("Emergency preparedness", 0.40),
        ],
    },
    {
        "mda": "Federal Staff Hospitals",
        "kind": "hospital",
        "weight": 0.05,
        "trend": 0.00,
        "programmes": [("Tertiary hospital services", 1.00)],
    },
]

CLASS_MIX = {
    "ministry": {"Personnel": 0.32, "Overhead": 0.23, "Capital": 0.45},
    "agency": {"Personnel": 0.30, "Overhead": 0.25, "Capital": 0.45},
    "hospital": {"Personnel": 0.58, "Overhead": 0.14, "Capital": 0.28},
    "fund": {"Personnel": 0.05, "Overhead": 0.05, "Capital": 0.90},
}
CLASS_UTILISATION = {"Personnel": 0.975, "Overhead": 0.915, "Capital": 0.785}

# ---------------------------------------------------------------------------
# States: 2022 population projection (millions), 2024 budget per capita,
# 2024 health share of total budget, and execution baseline.
# ---------------------------------------------------------------------------
STATES = [
    # state, zone, pop_2022_m, total_budget_pc_2024, health_share_2024, execution
    ("Abia", "South East", 4.14, 35_000, 8.5, 0.72),
    ("Adamawa", "North East", 4.75, 30_000, 9.0, 0.68),
    ("Akwa Ibom", "South South", 6.08, 85_000, 7.5, 0.80),
    ("Anambra", "South East", 5.79, 40_000, 9.0, 0.76),
    ("Bauchi", "North East", 7.54, 28_000, 10.0, 0.64),
    ("Bayelsa", "South South", 2.53, 80_000, 7.0, 0.79),
    ("Benue", "North Central", 6.14, 32_000, 8.5, 0.66),
    ("Borno", "North East", 6.61, 35_000, 9.0, 0.62),
    ("Cross River", "South South", 4.18, 40_000, 9.5, 0.75),
    ("Delta", "South South", 5.64, 70_000, 8.0, 0.82),
    ("Ebonyi", "South East", 3.32, 34_000, 8.0, 0.70),
    ("Edo", "South South", 4.46, 55_000, 8.5, 0.78),
    ("Ekiti", "South West", 3.51, 38_000, 9.5, 0.77),
    ("Enugu", "South East", 4.69, 45_000, 9.5, 0.80),
    ("FCT", "North Central", 4.21, 90_000, 7.5, 0.84),
    ("Gombe", "North East", 3.74, 30_000, 9.0, 0.67),
    ("Imo", "South East", 5.48, 38_000, 9.0, 0.73),
    ("Jigawa", "North West", 6.78, 28_000, 9.5, 0.65),
    ("Kaduna", "North West", 9.16, 40_000, 11.5, 0.71),
    ("Kano", "North West", 15.08, 29_000, 12.5, 0.63),
    ("Katsina", "North West", 9.30, 27_000, 10.5, 0.60),
    ("Kebbi", "North West", 5.57, 30_000, 9.5, 0.62),
    ("Kogi", "North Central", 4.62, 38_000, 9.0, 0.69),
    ("Kwara", "North Central", 3.55, 38_000, 10.0, 0.76),
    ("Lagos", "South West", 15.39, 147_000, 8.0, 0.88),
    ("Nasarawa", "North Central", 2.83, 32_000, 8.0, 0.71),
    ("Niger", "North Central", 6.33, 30_000, 9.0, 0.68),
    ("Ogun", "South West", 6.38, 48_000, 8.0, 0.79),
    ("Ondo", "South West", 5.15, 40_000, 8.5, 0.76),
    ("Osun", "South West", 4.71, 35_000, 8.5, 0.75),
    ("Oyo", "South West", 7.98, 45_000, 7.5, 0.77),
    ("Plateau", "North Central", 4.59, 35_000, 9.0, 0.70),
    ("Rivers", "South South", 7.30, 95_000, 6.0, 0.83),
    ("Sokoto", "North West", 6.39, 30_000, 10.5, 0.61),
    ("Taraba", "North East", 3.50, 28_000, 8.0, 0.65),
    ("Yobe", "North East", 3.65, 28_000, 8.5, 0.63),
    ("Zamfara", "North West", 5.70, 27_000, 9.5, 0.59),
]

# Relative growth of subnational budgets, indexed to 2024 = 1.0.
STATE_BUDGET_INDEX = {
    2015: 0.156, 2016: 0.211, 2017: 0.259, 2018: 0.317, 2019: 0.310,
    2020: 0.368, 2021: 0.472, 2022: 0.595, 2023: 0.759, 2024: 1.000, 2025: 1.900,
}


def _normalise(weights: np.ndarray) -> np.ndarray:
    return weights / weights.sum()


def build_federal() -> pd.DataFrame:
    rows: list[dict] = []

    mda_trend = np.array([spec["trend"] for spec in MDA_SPECS])
    base_weights = np.array([spec["weight"] for spec in MDA_SPECS])
    class_trend = {kind: np.array([0.02, 0.02, 0.03]) for kind in CLASS_MIX}

    for year in YEARS:
        total_approved = FEDERAL_HEALTH_BN[year] * 1_000_000_000
        progress = (year - 2015) / (2025 - 2015)
        weights = base_weights * (1 + mda_trend * progress)
        weights = weights * RNG.normal(1.0, 0.03, len(weights))
        weights = _normalise(weights)

        # Revision and release/execution envelopes for the year
        revision_factor = 1 + RNG.uniform(0.0, 0.06)
        if year == 2020:  # COVID-19 supplementary health spending
            revision_factor = 1.09
        release_target = total_approved * RELEASE_RATE[year]
        execution_target = total_approved * EXECUTION_RATE[year]

        year_rows: list[dict] = []
        for spec, mda_weight in zip(MDA_SPECS, weights):
            mda_approved = total_approved * mda_weight
            mix = CLASS_MIX[spec["kind"]]
            keys = list(mix)
            shares = np.array([mix[k] for k in keys]) * (1 + class_trend[spec["kind"]] * progress)
            shares = _normalise(shares)
            for programme, programme_share in spec["programmes"]:
                prog_approved = mda_approved * programme_share
                for cls, cls_share in zip(keys, shares):
                    approved = prog_approved * cls_share * RNG.normal(1.0, 0.05)
                    approved = max(approved, 0.0)
                    revised = approved * revision_factor * RNG.normal(1.0, 0.02)
                    released = approved * min(0.99, RELEASE_RATE[year] + RNG.normal(0.0, 0.04))
                    spent = released * CLASS_UTILISATION[cls] * RNG.normal(1.0, 0.02)
                    year_rows.append(
                        {
                            "year": year,
                            "government_level": "Federal",
                            "state": "Nigeria",
                            "mda": spec["mda"],
                            "programme": programme,
                            "economic_class": cls,
                            "approved_budget": approved,
                            "revised_budget": revised,
                            "amount_released": released,
                            "actual_expenditure": spent,
                            "source": "Budget Office of the Federation; BudgIT health financing analysis",
                            "data_status": "published_aggregate",
                            "notes": (
                                "Year total anchored to published federal health allocation; "
                                "MDA/programme/economic-class split and release/expenditure paths modelled."
                            ),
                        }
                    )

        frame = pd.DataFrame(year_rows)
        # Normalise approved exactly to the published envelope, then scale
        # releases and spending to the year's execution envelope.
        frame["approved_budget"] *= total_approved / frame["approved_budget"].sum()
        frame["revised_budget"] *= (
            frame["approved_budget"] * revision_factor
        ).sum() / frame["revised_budget"].sum()
        frame["amount_released"] *= release_target / frame["amount_released"].sum()
        frame["amount_released"] = np.minimum(
            frame["amount_released"], frame["approved_budget"] * 0.999
        )
        frame["amount_released"] *= release_target / frame["amount_released"].sum()
        frame["actual_expenditure"] *= execution_target / frame["actual_expenditure"].sum()
        frame["actual_expenditure"] = np.minimum(
            frame["actual_expenditure"], frame["amount_released"] * 0.995
        )
        rows.extend(frame.to_dict("records"))

    return pd.DataFrame(rows)


def build_states(national_population: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    pop_lookup = dict(zip(national_population["year"], national_population["population"]))
    state_pop_shares = {
        name: pop / sum(s[2] for s in STATES) for name, _, pop, _, _, _ in STATES
    }

    health_rows: list[dict] = []
    total_rows: list[dict] = []

    for year in YEARS:
        national_pop = pop_lookup.get(year)
        if national_pop is None:
            national_pop = pop_lookup[max(pop_lookup)]
        index = STATE_BUDGET_INDEX[year]
        for name, zone, pop_m, budget_pc, health_share, execution in STATES:
            population = national_pop * state_pop_shares[name]
            total_budget = budget_pc * population * index * RNG.normal(1.0, 0.035)
            total_budget = max(total_budget, 1_000_000_000)

            share = health_share + 0.18 * (year - 2024) + RNG.normal(0.0, 0.22)
            share = float(np.clip(share, 3.5, 14.5))
            approved = total_budget * share / 100

            revised = approved * float(np.clip(RNG.normal(1.01, 0.03), 0.95, 1.10))
            exec_rate = execution + 0.004 * (year - 2015) + RNG.normal(0.0, 0.025)
            exec_rate = float(np.clip(exec_rate, 0.45, 0.95))
            release_rate = float(np.clip(exec_rate + RNG.uniform(0.04, 0.13), 0.55, 0.99))
            released = approved * release_rate
            spent = approved * exec_rate

            health_rows.append(
                {
                    "year": year,
                    "government_level": "State",
                    "state": name,
                    "zone": zone,
                    "mda": "State Ministry of Health",
                    "programme": "State health sector",
                    "economic_class": "Total",
                    "approved_budget": approved,
                    "revised_budget": revised,
                    "amount_released": released,
                    "actual_expenditure": spent,
                    "source": "BudgIT State of States; NGF Public Finance Database",
                    "data_status": "modelled",
                    "notes": (
                        "State total budget and health share calibrated to state budget benchmarks; "
                        "release and expenditure modelled. Replace with audited state data."
                    ),
                }
            )
            total_rows.append(
                {
                    "year": year,
                    "government_level": "State",
                    "state": name,
                    "total_budget": total_budget,
                    "source": "BudgIT State of States; NGF Public Finance Database",
                    "data_status": "modelled",
                }
            )

    return pd.DataFrame(health_rows), pd.DataFrame(total_rows)


def main() -> None:
    pop_path = OUT / "population_nigeria.csv"
    if not pop_path.exists():
        raise SystemExit(
            "population_nigeria.csv is missing. Run scripts/fetch_worldbank.py first."
        )
    population = pd.read_csv(pop_path)

    federal = build_federal()
    states, state_totals = build_states(population)

    # Government-wide budget totals (health numerator is in the health files)
    federal_totals = pd.DataFrame(
        [
            {
                "year": year,
                "government_level": "Federal",
                "state": "Nigeria",
                "total_budget": FEDERAL_TOTAL_BN[year] * 1_000_000_000,
                "source": "Budget Office of the Federation; BudgIT",
                "data_status": "published_aggregate",
            }
            for year in YEARS
        ]
    )
    totals = pd.concat([federal_totals, state_totals], ignore_index=True)

    # Population table: national plus state estimates
    state_pop = states[["year", "state"]].drop_duplicates().copy()
    state_pop_shares = {
        name: pop / sum(s[2] for s in STATES) for name, _, pop, _, _, _ in STATES
    }
    state_pop["population"] = state_pop.apply(
        lambda r: population.loc[population["year"] == r["year"], "population"].iloc[0]
        * state_pop_shares[r["state"]],
        axis=1,
    )
    state_pop["source"] = "World Bank national population x NBS 2022 state shares"
    state_pop["data_status"] = "derived"
    national_pop = population.copy()
    national_pop["state"] = "Nigeria"
    population_out = pd.concat(
        [national_pop[["year", "state", "population", "source", "data_status"]], state_pop],
        ignore_index=True,
    ).sort_values(["year", "state"])

    federal.to_csv(OUT / "federal_health_budget.csv", index=False)
    states.to_csv(OUT / "state_health_budget.csv", index=False)
    totals.to_csv(OUT / "government_budgets.csv", index=False)
    population_out.to_csv(OUT / "population.csv", index=False)

    print(f"Federal rows: {len(federal):,} ({federal['year'].min()}-{federal['year'].max()})")
    print(f"State rows:   {len(states):,} ({states['state'].nunique()} states/FCT)")
    print(f"Totals rows:  {len(totals):,}")
    print(f"Population:   {len(population_out):,}")

    fed = federal.groupby("year")[["approved_budget", "amount_released", "actual_expenditure"]].sum()
    fed_total = federal_totals.set_index("year")["total_budget"]
    summary = pd.DataFrame(
        {
            "approved_bn": fed["approved_budget"] / 1e9,
            "share_pct": fed["approved_budget"] / fed_total * 100,
            "release_pct": fed["amount_released"] / fed["approved_budget"] * 100,
            "execution_pct": fed["actual_expenditure"] / fed["approved_budget"] * 100,
        }
    ).round(1)
    print("\nFederal calibration check:")
    print(summary.to_string())


if __name__ == "__main__":
    main()
