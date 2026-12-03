#!/usr/bin/env python3
"""Estimate how many small modular reactors (SMRs) a data center campus needs.

All defaults are rough public estimates, not vendor specifications.
"""
import argparse
import math

HOURS_PER_YEAR = 8760


def main():
    p = argparse.ArgumentParser(description="SMR count estimator for an AI data center")
    p.add_argument("--gpus", type=int, default=100_000, help="number of accelerators")
    p.add_argument("--watts-per-gpu", type=float, default=1400,
                   help="all-in IT watts per GPU incl. CPU, memory, network (estimate)")
    p.add_argument("--pue", type=float, default=1.25, help="power usage effectiveness")
    p.add_argument("--reactor-mwe", type=float, default=300,
                   help="net electric output per reactor module, MW (SMR designs span ~50-300)")
    p.add_argument("--capacity-factor", type=float, default=0.92,
                   help="fraction of the year a reactor is producing (refueling, outages)")
    p.add_argument("--spares", type=int, default=1,
                   help="extra reactors so load is covered while one is offline (N+spares)")
    p.add_argument("--load-factor", type=float, default=0.85,
                   help="average facility load as a fraction of peak")
    a = p.parse_args()

    it_mw = a.gpus * a.watts_per_gpu / 1e6
    peak_mw = it_mw * a.pue
    avg_mw = peak_mw * a.load_factor
    annual_gwh = avg_mw * HOURS_PER_YEAR / 1000

    n_peak = math.ceil(peak_mw / a.reactor_mwe)
    n_total = n_peak + a.spares
    online_avg = n_total * a.capacity_factor
    gen_gwh = n_total * a.reactor_mwe * a.capacity_factor * HOURS_PER_YEAR / 1000
    surplus_gwh = gen_gwh - annual_gwh
    online_mw_expected = online_avg * a.reactor_mwe

    print(f"IT load:                 {it_mw:8.1f} MW")
    print(f"Facility peak (x PUE):   {peak_mw:8.1f} MW")
    print(f"Facility average:        {avg_mw:8.1f} MW")
    print(f"Annual consumption:      {annual_gwh:8.0f} GWh")
    print()
    print(f"Reactors to cover peak:  {n_peak:8d} x {a.reactor_mwe:.0f} MWe")
    print(f"Total with N+{a.spares}:       {n_total:8d} reactors")
    print(f"Expected online capacity:{online_mw_expected:8.0f} MW (avg, at {a.capacity_factor:.0%} CF)")
    print(f"Annual generation:       {gen_gwh:8.0f} GWh")
    print(f"Surplus to grid/storage: {surplus_gwh:8.0f} GWh/yr")
    if online_mw_expected < peak_mw:
        print("Warning: expected online capacity is below facility peak; add spares or grid backup.")


if __name__ == "__main__":
    main()
