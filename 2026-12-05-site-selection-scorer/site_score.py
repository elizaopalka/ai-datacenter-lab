#!/usr/bin/env python3
"""Rank candidate AI data center sites with a simple weighted score.

Each site is described by six factors. Every factor is min-max normalized
across the candidates (0 = worst, 1 = best), multiplied by its weight, and
summed. The default sites are made-up examples, not real locations.
"""
import argparse

# name: (higher_is_better, default_weight, description)
FACTORS = {
    "power_price": (False, 0.30, "electricity price, $/MWh"),
    "grid_carbon": (False, 0.15, "grid carbon intensity, gCO2/kWh"),
    "free_cooling": (True, 0.15, "hours/year cool enough for economizer cooling"),
    "water_stress": (False, 0.10, "water stress index, 0 (low) to 5 (high)"),
    "interconnect_years": (False, 0.20, "expected wait for grid connection, years"),
    "latency_ms": (False, 0.10, "round-trip latency to main users, ms"),
}

# Illustrative example sites (rough, invented numbers for demonstration only).
DEFAULT_SITES = [
    "CheapHydroNorth,45,30,6500,1,4,40",
    "SunnyDesert,55,350,2500,4,3,25",
    "MetroEdge,90,400,3500,2,2,5",
    "WindyPlains,40,450,5000,2,5,30",
]


def parse_site(text):
    parts = [p.strip() for p in text.split(",")]
    if len(parts) != 1 + len(FACTORS):
        raise argparse.ArgumentTypeError(
            f"expected name + {len(FACTORS)} numbers, got: {text!r}")
    return parts[0], dict(zip(FACTORS, map(float, parts[1:])))


def score(sites, weights):
    total_w = sum(weights.values()) or 1.0
    results = []
    for name, vals in sites:
        s = 0.0
        for f, (higher_better, _, _) in FACTORS.items():
            col = [v[f] for _, v in sites]
            lo, hi = min(col), max(col)
            norm = 0.5 if hi == lo else (vals[f] - lo) / (hi - lo)
            if not higher_better:
                norm = 1 - norm
            s += weights[f] * norm
        results.append((s / total_w * 100, name, vals))
    return sorted(results, reverse=True)


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--site", action="append", type=parse_site,
                   help="name,power_price,grid_carbon,free_cooling,water_stress,"
                        "interconnect_years,latency_ms (repeatable)")
    for f, (_, w, desc) in FACTORS.items():
        p.add_argument(f"--w-{f.replace('_', '-')}", type=float, default=w,
                       dest=f"w_{f}", help=f"weight for {desc} (default {w})")
    a = p.parse_args()
    sites = a.site or [parse_site(s) for s in DEFAULT_SITES]
    if len(sites) < 2:
        p.error("give at least two sites to compare")
    weights = {f: getattr(a, f"w_{f}") for f in FACTORS}

    print(f"{'Rank':<5}{'Site':<18}{'Score':>6}  " + " ".join(f"{f[:11]:>11}" for f in FACTORS))
    for i, (s, name, vals) in enumerate(score(sites, weights), 1):
        print(f"{i:<5}{name:<18}{s:6.1f}  " + " ".join(f"{vals[f]:>11g}" for f in FACTORS))
    print("\nScores are relative to this candidate list only (0-100).")


if __name__ == "__main__":
    main()
