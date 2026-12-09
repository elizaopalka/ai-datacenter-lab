#!/usr/bin/env python3
"""Estimate the pipeline-parallel "bubble" (idle time) in a training step.

With a GPipe / 1F1B style schedule, p pipeline stages and m micro-batches,
the idle fraction is roughly (p - 1) / (m + p - 1). An interleaved schedule
with v virtual stages per GPU cuts the bubble to about (p - 1) / (v*m + p - 1).
"""
import argparse


def bubble_fraction(stages, microbatches, virtual=1):
    return (stages - 1) / (virtual * microbatches + stages - 1)


def main():
    ap = argparse.ArgumentParser(description="Pipeline-parallel bubble estimator")
    ap.add_argument("--stages", type=int, default=8, help="pipeline stages (p)")
    ap.add_argument("--microbatches", type=int, default=32, help="micro-batches per step (m)")
    ap.add_argument("--virtual", type=int, default=1, help="interleaved virtual stages per GPU (v)")
    ap.add_argument("--gpus", type=int, default=4096, help="GPUs in the job")
    ap.add_argument("--gpu-hour-cost", type=float, default=2.50, help="USD per GPU-hour (rough estimate)")
    ap.add_argument("--hours", type=float, default=720, help="wall-clock training hours")
    a = ap.parse_args()
    if a.stages < 1 or a.microbatches < 1 or a.virtual < 1:
        ap.error("stages, microbatches and virtual must be >= 1")

    b = bubble_fraction(a.stages, a.microbatches, a.virtual)
    gpu_hours = a.gpus * a.hours
    idle_hours = gpu_hours * b
    print(f"Stages p={a.stages}, micro-batches m={a.microbatches}, virtual v={a.virtual}")
    print(f"Bubble (idle) fraction : {b:6.1%}")
    print(f"Pipeline efficiency    : {1 - b:6.1%}")
    print(f"Idle GPU-hours         : {idle_hours:,.0f} of {gpu_hours:,.0f}")
    print(f"Approx. cost of bubble : ${idle_hours * a.gpu_hour_cost:,.0f}")
    print("\nBubble vs micro-batch count (same p and v):")
    for m in (4, 8, 16, 32, 64, 128):
        print(f"  m={m:4d}  bubble={bubble_fraction(a.stages, m, a.virtual):6.1%}")
    print("\nIgnores communication time, uneven stages and memory limits; estimates only.")


if __name__ == "__main__":
    main()
