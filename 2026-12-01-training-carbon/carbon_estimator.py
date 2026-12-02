#!/usr/bin/env python3
"""Estimate energy use and CO2 emissions of a GPU training run.

All defaults are rough public estimates, not vendor specs or measured data.
"""
import argparse

# Illustrative grid carbon intensities in gCO2e per kWh (rough estimates).
GRID_EXAMPLES = {
    "low-carbon (hydro/nuclear heavy)": 40,
    "mixed grid (roughly US average)": 380,
    "gas heavy": 450,
    "coal heavy": 750,
}


def energy_kwh(gpus, gpu_watts, util, overhead, pue, hours):
    """Facility energy: GPU draw, plus server overhead, scaled by PUE."""
    it_kw = gpus * gpu_watts * util * overhead / 1000
    return it_kw * pue * hours


def main():
    p = argparse.ArgumentParser(description="Training run carbon footprint estimator")
    p.add_argument("--gpus", type=int, default=1024, help="number of GPUs")
    p.add_argument("--gpu-watts", type=float, default=700, help="GPU max power in W (est.)")
    p.add_argument("--util", type=float, default=0.75, help="average draw as fraction of max power")
    p.add_argument("--overhead", type=float, default=1.3,
                   help="multiplier for CPUs, memory, network, storage (est.)")
    p.add_argument("--pue", type=float, default=1.2, help="power usage effectiveness")
    p.add_argument("--days", type=float, default=30, help="training duration in days")
    p.add_argument("--grid", type=float, default=380, help="grid intensity, gCO2e/kWh")
    p.add_argument("--clean-share", type=float, default=0.0,
                   help="fraction of energy matched by carbon-free supply (0-1)")
    a = p.parse_args()

    if not 0 <= a.clean_share <= 1 or a.util <= 0 or a.pue < 1:
        p.error("check --clean-share (0-1), --util (>0) and --pue (>=1)")

    hours = a.days * 24
    kwh = energy_kwh(a.gpus, a.gpu_watts, a.util, a.overhead, a.pue, hours)
    tonnes = kwh * (1 - a.clean_share) * a.grid / 1e6

    print(f"Run: {a.gpus} GPUs for {a.days:g} days ({hours:,.0f} h)")
    print(f"Facility energy:   {kwh / 1000:,.1f} MWh")
    print(f"Average load:      {kwh / hours / 1000:,.2f} MW")
    print(f"Emissions:         {tonnes:,.1f} t CO2e "
          f"(grid {a.grid:g} g/kWh, {a.clean_share:.0%} carbon-free)")
    # A typical passenger car emits very roughly 4-5 t CO2 per year.
    print(f"  ~ {tonnes / 4.6:,.1f} car-years of driving (rough comparison)")

    print("\nSame run on example grids (no carbon-free matching):")
    for name, g in GRID_EXAMPLES.items():
        print(f"  {name:<34} {g:>4} g/kWh -> {kwh * g / 1e6:>9,.1f} t CO2e")


if __name__ == "__main__":
    main()
