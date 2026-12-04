#!/usr/bin/env python3
"""Estimate how much of a GPU cluster's paid-for time turns into useful training work.

Goodput is the product of several fractions: how much of the fleet is healthy,
how much of the healthy fleet the scheduler keeps busy, how much busy time is
lost to failures/restarts, and how efficiently busy GPUs use their peak FLOPs.
All defaults are rough illustrative estimates, not measurements.
"""
import argparse


def main():
    p = argparse.ArgumentParser(description="GPU cluster goodput estimator")
    p.add_argument("--gpus", type=int, default=4096, help="GPUs in the cluster")
    p.add_argument("--peak-tflops", type=float, default=1000.0,
                   help="peak dense BF16 TFLOPS per GPU (rough estimate)")
    p.add_argument("--cost-per-gpu-hour", type=float, default=2.50,
                   help="all-in cost per GPU-hour in USD (rough estimate)")
    p.add_argument("--healthy", type=float, default=0.97,
                   help="fraction of GPUs healthy and schedulable")
    p.add_argument("--allocated", type=float, default=0.85,
                   help="fraction of healthy GPUs the scheduler keeps allocated")
    p.add_argument("--restart-loss", type=float, default=0.05,
                   help="fraction of allocated time lost to failures, restarts and recompute")
    p.add_argument("--mfu", type=float, default=0.40,
                   help="model FLOPs utilization while running")
    p.add_argument("--days", type=float, default=30.0, help="period length in days")
    a = p.parse_args()

    for name in ("healthy", "allocated", "restart_loss", "mfu"):
        v = getattr(a, name)
        if not 0 <= v <= 1:
            p.error(f"--{name.replace('_', '-')} must be between 0 and 1")

    hours = a.days * 24
    paid_gpu_hours = a.gpus * hours
    stages = [
        ("Healthy", a.healthy),
        ("Allocated by scheduler", a.allocated),
        ("Not lost to restarts", 1 - a.restart_loss),
        ("Model FLOPs utilization", a.mfu),
    ]

    print(f"Cluster: {a.gpus:,} GPUs over {a.days:g} days = {paid_gpu_hours:,.0f} paid GPU-hours")
    print(f"{'Stage':<26}{'Factor':>8}{'Cumulative':>12}")
    cum = 1.0
    for label, f in stages:
        cum *= f
        print(f"{label:<26}{f:>8.2f}{cum:>12.1%}")

    useful_hours = paid_gpu_hours * cum
    peak_flops = paid_gpu_hours * 3600 * a.peak_tflops * 1e12
    useful_flops = peak_flops * cum
    total_cost = paid_gpu_hours * a.cost_per_gpu_hour
    print()
    print(f"Peak-equivalent useful GPU-hours: {useful_hours:,.0f}")
    print(f"Useful compute: {useful_flops:.2e} FLOPs (of {peak_flops:.2e} peak)")
    print(f"Total cost: ${total_cost:,.0f}")
    print(f"Effective cost per peak-equivalent GPU-hour: ${total_cost / useful_hours:,.2f}")
    print(f"Cost per 1e18 useful FLOPs (1 exaFLOP): ${total_cost / (useful_flops / 1e18):,.4f}")


if __name__ == "__main__":
    main()
