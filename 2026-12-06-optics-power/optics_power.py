#!/usr/bin/env python3
"""Estimate the power, energy cost and failures of cluster network optics."""
import argparse


def parse_args():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--gpus", type=int, default=16384)
    p.add_argument("--ports-per-gpu", type=int, default=1,
                   help="network ports per GPU (default 1)")
    p.add_argument("--tiers", type=int, default=3,
                   help="switch tiers in a non-blocking fat-tree (default 3)")
    p.add_argument("--dsp-watts", type=float, default=15.0,
                   help="watts per DSP pluggable module")
    p.add_argument("--lpo-watts", type=float, default=9.0,
                   help="watts per linear pluggable (no DSP) module")
    p.add_argument("--cpo-watts", type=float, default=6.0,
                   help="watts per co-packaged port end")
    p.add_argument("--copper-watts", type=float, default=0.1,
                   help="watts per passive copper cable end")
    p.add_argument("--afr", type=float, default=0.01,
                   help="annual failure rate per pluggable module")
    p.add_argument("--pue", type=float, default=1.2)
    p.add_argument("--price", type=float, default=0.07, help="$/kWh")
    a = p.parse_args()
    if min(a.gpus, a.ports_per_gpu, a.tiers) < 1:
        p.error("--gpus, --ports-per-gpu and --tiers must be at least 1")
    return a


def main():
    a = parse_args()
    # A non-blocking network has the same number of links at every layer.
    layer = a.gpus * a.ports_per_gpu
    host_ends = 2 * layer                    # GPU server to first switch
    fabric_ends = 2 * layer * (a.tiers - 1)  # switch to switch

    # name, host watts per end, fabric watts per end, pluggable modules
    designs = [
        ("All DSP pluggables", a.dsp_watts, a.dsp_watts,
         host_ends + fabric_ends),
        ("Copper to GPU + DSP", a.copper_watts, a.dsp_watts, fabric_ends),
        ("All linear pluggables", a.lpo_watts, a.lpo_watts,
         host_ends + fabric_ends),
        ("DSP to GPU + co-packaged", a.dsp_watts, a.cpo_watts, host_ends),
    ]

    print(f"{a.gpus:,} GPUs, {a.tiers} tiers: {layer * a.tiers:,} links, "
          f"{host_ends + fabric_ends:,} link ends\n")
    print(f"{'Design':<26}{'MW':>7}{'W/GPU':>8}{'$/year':>13}{'Failures/wk':>13}")
    for name, host_w, fabric_w, modules in designs:
        watts = host_ends * host_w + fabric_ends * fabric_w
        cost = watts / 1000 * a.pue * 8760 * a.price
        fails = modules * a.afr / 52
        print(f"{name:<26}{watts / 1e6:>7.2f}{watts / a.gpus:>8.1f}"
              f"{cost:>13,.0f}{fails:>13.1f}")
    print("\nMW and W/GPU are optics only; $/year includes PUE. Failures count "
          "pluggables only.")


if __name__ == "__main__":
    main()
