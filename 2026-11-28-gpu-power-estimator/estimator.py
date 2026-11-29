"""GPU cluster power, energy, cost and carbon estimator.

Estimates how much power an AI training cluster draws at the wall,
how much energy it uses in a year, what that costs, and its emissions.

Usage:
    python estimator.py                       # default: 1,024 GPUs at 700 W
    python estimator.py --gpus 4096 --gpu-watts 1000 --pue 1.2
"""

import argparse

HOURS_PER_YEAR = 8760


def estimate(gpus, gpu_watts, overhead, utilization, pue, price_kwh, grid_kg_per_kwh):
    # Per-GPU server share: CPUs, memory, NICs, fans, storage add `overhead`
    it_kw = gpus * gpu_watts * (1 + overhead) * utilization / 1000
    facility_kw = it_kw * pue  # PUE = total facility power / IT power
    annual_mwh = facility_kw * HOURS_PER_YEAR / 1000
    return {
        "IT load (kW)": it_kw,
        "Facility load (kW)": facility_kw,
        "Cooling & other overhead (kW)": facility_kw - it_kw,
        "Annual energy (MWh)": annual_mwh,
        "Annual electricity cost ($)": annual_mwh * 1000 * price_kwh,
        "Annual emissions (t CO2e)": annual_mwh * grid_kg_per_kwh,
        "US homes equivalent": annual_mwh / 10.5,  # ~10.5 MWh/home/year
    }


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--gpus", type=int, default=1024)
    p.add_argument("--gpu-watts", type=float, default=700, help="GPU TDP in watts (H100 SXM ~700)")
    p.add_argument("--overhead", type=float, default=0.5, help="non-GPU server power as a fraction of GPU power")
    p.add_argument("--utilization", type=float, default=0.8, help="average fraction of peak power drawn")
    p.add_argument("--pue", type=float, default=1.3, help="power usage effectiveness of the facility")
    p.add_argument("--price", type=float, default=0.08, help="electricity price in $/kWh")
    p.add_argument("--grid", type=float, default=0.37, help="grid carbon intensity in kg CO2e/kWh")
    a = p.parse_args()

    results = estimate(a.gpus, a.gpu_watts, a.overhead, a.utilization, a.pue, a.price, a.grid)
    print(f"Cluster: {a.gpus:,} GPUs @ {a.gpu_watts:.0f} W, PUE {a.pue}")
    for name, value in results.items():
        print(f"  {name:<32} {value:>14,.1f}")


if __name__ == "__main__":
    main()
