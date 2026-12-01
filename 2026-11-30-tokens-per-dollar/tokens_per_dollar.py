#!/usr/bin/env python3
"""Estimate the cost of serving LLM tokens from GPU rental price and throughput.

All defaults are rough public estimates for illustration only. Real throughput
depends heavily on the model, batch size, sequence length and serving stack.
"""
import argparse


def main():
    p = argparse.ArgumentParser(description="Inference cost per million tokens estimator")
    p.add_argument("--gpu-hour-cost", type=float, default=2.50,
                   help="all-in cost per GPU-hour in USD (default: 2.50, rough estimate)")
    p.add_argument("--tokens-per-sec", type=float, default=1500,
                   help="output tokens/s per GPU at full load (default: 1500, rough estimate)")
    p.add_argument("--utilization", type=float, default=0.6,
                   help="average fraction of time the GPU is serving at full load (default: 0.6)")
    p.add_argument("--gpu-kw", type=float, default=0.7,
                   help="average GPU board power in kW (default: 0.7, rough estimate)")
    p.add_argument("--pue", type=float, default=1.3, help="facility PUE (default: 1.3)")
    p.add_argument("--kwh-price", type=float, default=0.08,
                   help="electricity price in USD/kWh (default: 0.08)")
    p.add_argument("--price-per-m", type=float, default=None,
                   help="optional selling price per million tokens, to show margin")
    a = p.parse_args()

    if not (0 < a.utilization <= 1):
        p.error("--utilization must be in (0, 1]")
    if a.tokens_per_sec <= 0 or a.gpu_hour_cost < 0:
        p.error("--tokens-per-sec must be > 0 and --gpu-hour-cost >= 0")

    tokens_per_hour = a.tokens_per_sec * 3600 * a.utilization
    cost_per_m = a.gpu_hour_cost / tokens_per_hour * 1e6
    tokens_per_dollar = tokens_per_hour / a.gpu_hour_cost if a.gpu_hour_cost else float("inf")

    # Energy share: power is drawn for the whole hour, not just busy time.
    energy_cost_hour = a.gpu_kw * a.pue * a.kwh_price
    energy_per_m = energy_cost_hour / tokens_per_hour * 1e6
    kwh_per_m = a.gpu_kw * a.pue / tokens_per_hour * 1e6

    print("Inference economics (rough estimate)")
    print(f"  Effective tokens per GPU-hour : {tokens_per_hour:,.0f}")
    print(f"  Tokens per dollar             : {tokens_per_dollar:,.0f}")
    print(f"  Cost per 1M tokens            : ${cost_per_m:.3f}")
    print(f"  Energy per 1M tokens          : {kwh_per_m:.3f} kWh (facility, incl. PUE)")
    print(f"  Electricity cost per 1M tokens: ${energy_per_m:.4f}"
          f" ({energy_per_m / cost_per_m * 100:.1f}% of GPU-hour cost)" if cost_per_m else "")
    if a.price_per_m is not None:
        margin = a.price_per_m - cost_per_m
        print(f"  Gross margin at ${a.price_per_m:.2f}/1M     : ${margin:.3f}"
              f" ({margin / a.price_per_m * 100:.0f}%)" if a.price_per_m else "")

    print("\nCost per 1M tokens vs utilization:")
    for u in (0.2, 0.4, 0.6, 0.8, 1.0):
        c = a.gpu_hour_cost / (a.tokens_per_sec * 3600 * u) * 1e6
        print(f"  {u:>4.0%} -> ${c:.3f}")


if __name__ == "__main__":
    main()
