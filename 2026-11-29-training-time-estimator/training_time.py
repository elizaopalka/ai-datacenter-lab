#!/usr/bin/env python3
"""Estimate training compute, wall-clock time and GPU-hours for a dense model.

Uses the common approximation: training FLOPs ~= 6 * parameters * tokens.
All defaults are rough public estimates, not vendor specs.
"""
import argparse


def main():
    p = argparse.ArgumentParser(description="Rough LLM training time estimator")
    p.add_argument("--params-b", type=float, default=70.0,
                   help="model parameters, in billions (default 70)")
    p.add_argument("--tokens-t", type=float, default=2.0,
                   help="training tokens, in trillions (default 2)")
    p.add_argument("--gpus", type=int, default=2048,
                   help="number of accelerators (default 2048)")
    p.add_argument("--peak-tflops", type=float, default=1000.0,
                   help="peak dense BF16 TFLOPS per GPU, rough estimate (default 1000)")
    p.add_argument("--mfu", type=float, default=0.40,
                   help="model FLOPs utilization, 0-1 (default 0.40)")
    p.add_argument("--gpu-hour-cost", type=float, default=2.50,
                   help="assumed $ per GPU-hour (default 2.50)")
    a = p.parse_args()

    if not 0 < a.mfu <= 1:
        p.error("--mfu must be between 0 and 1")
    if a.gpus <= 0 or a.peak_tflops <= 0:
        p.error("--gpus and --peak-tflops must be positive")

    params = a.params_b * 1e9
    tokens = a.tokens_t * 1e12
    total_flops = 6 * params * tokens
    effective_per_gpu = a.peak_tflops * 1e12 * a.mfu
    cluster_flops = effective_per_gpu * a.gpus

    seconds = total_flops / cluster_flops
    days = seconds / 86400
    gpu_hours = seconds / 3600 * a.gpus
    cost = gpu_hours * a.gpu_hour_cost

    print(f"Model:            {a.params_b:g}B params, {a.tokens_t:g}T tokens")
    print(f"Tokens/param:     {tokens / params:,.1f}")
    print(f"Training compute: {total_flops:.2e} FLOPs")
    print(f"Cluster:          {a.gpus:,} GPUs x {a.peak_tflops:g} TFLOPS x {a.mfu:.0%} MFU")
    print(f"Effective rate:   {cluster_flops / 1e15:,.0f} PFLOP/s")
    print(f"Wall-clock time:  {days:,.1f} days ({seconds / 3600:,.0f} hours)")
    print(f"GPU-hours:        {gpu_hours:,.0f}")
    print(f"Compute cost:     ${cost:,.0f} (at ${a.gpu_hour_cost:.2f}/GPU-hour)")
    print("Note: ignores failures, restarts, evals and data loading stalls.")


if __name__ == "__main__":
    main()
