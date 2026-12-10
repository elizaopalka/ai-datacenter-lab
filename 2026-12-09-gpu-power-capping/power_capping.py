#!/usr/bin/env python3
"""Estimate how GPU power capping trades per-GPU speed for fleet throughput
when a site has a fixed power budget.

Model (rough, illustrative):
  per-GPU throughput  ~ cap_fraction ** alpha
  GPUs that fit       = site_it_power / (gpu_watts * cap + other_watts_per_gpu)
  fleet throughput    = GPUs * per-GPU throughput
"""
import argparse


def parse_caps(text):
    caps = [float(c) for c in text.split(",") if c.strip()]
    if any(not 0 < c <= 1 for c in caps):
        raise argparse.ArgumentTypeError("caps must be fractions in (0, 1]")
    return caps


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--site-mw", type=float, default=50.0,
                   help="IT power available for servers, MW (default 50)")
    p.add_argument("--gpu-watts", type=float, default=1000.0,
                   help="uncapped GPU board power, W (rough estimate, default 1000)")
    p.add_argument("--other-watts", type=float, default=400.0,
                   help="CPU/NIC/fans/switch share per GPU, W (rough estimate, default 400)")
    p.add_argument("--alpha", type=float, default=0.4,
                   help="throughput sensitivity to power; 0 = none, 1 = linear (default 0.4)")
    p.add_argument("--gpu-cost", type=float, default=35000.0,
                   help="all-in capex per GPU incl. server share, USD (rough, default 35000)")
    p.add_argument("--caps", type=parse_caps, default=parse_caps("1.0,0.9,0.8,0.7,0.6"),
                   help="comma-separated cap fractions of GPU power (default 1.0,0.9,0.8,0.7,0.6)")
    a = p.parse_args()

    site_w = a.site_mw * 1e6  # fixed budget, so fleet gain = perf-per-watt gain
    base = None
    print(f"Site IT power {a.site_mw:.1f} MW, GPU {a.gpu_watts:.0f} W, "
          f"other {a.other_watts:.0f} W/GPU, alpha {a.alpha}")
    print(f"{'cap':>5} {'W/GPU':>7} {'GPUs':>8} {'per-GPU':>8} {'fleet':>7} "
          f"{'capex $M':>9} {'$/perf':>7}")
    for cap in sorted(a.caps, reverse=True):
        w_per_gpu = a.gpu_watts * cap + a.other_watts
        gpus = int(site_w // w_per_gpu)
        per_gpu = cap ** a.alpha
        fleet = gpus * per_gpu
        capex = gpus * a.gpu_cost
        if base is None:
            base = (fleet, capex / fleet)
        print(f"{cap:>5.0%} {w_per_gpu:>7.0f} {gpus:>8,} {per_gpu:>8.2f} "
              f"{fleet / base[0]:>7.2f} "
              f"{capex / 1e6:>9,.0f} {capex / fleet / base[1]:>7.2f}")
    print("\nfleet and $/perf are relative to the first (highest) cap.")
    print("All defaults are rough public estimates; measure alpha on your own workload.")


if __name__ == "__main__":
    main()
