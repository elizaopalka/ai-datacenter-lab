#!/usr/bin/env python3
"""Estimate cluster failure rate and the best checkpoint interval for a training job.

Uses the Young/Daly approximation: optimal interval ~ sqrt(2 * C * MTBF),
where C is the time to write one checkpoint and MTBF is the cluster's mean
time between failures. All defaults are rough public estimates.
"""
import argparse
import math


def main():
    p = argparse.ArgumentParser(description="Checkpoint interval and failure overhead estimator")
    p.add_argument("--gpus", type=int, default=16384, help="number of GPUs in the job")
    p.add_argument("--gpu-mtbf-hours", type=float, default=50000,
                   help="mean hours between job-interrupting failures per GPU (includes host, network, etc.; rough estimate)")
    p.add_argument("--checkpoint-minutes", type=float, default=2.0, help="time to write one checkpoint")
    p.add_argument("--restart-minutes", type=float, default=10.0, help="time to detect a failure, reload, and resume")
    p.add_argument("--interval-minutes", type=float, default=None,
                   help="compare against your own checkpoint interval (optional)")
    p.add_argument("--job-days", type=float, default=30.0, help="wall-clock length of the training run")
    a = p.parse_args()

    cluster_mtbf_h = a.gpu_mtbf_hours / a.gpus
    mtbf_min = cluster_mtbf_h * 60
    c, r = a.checkpoint_minutes, a.restart_minutes

    def overhead(t):
        # time spent writing checkpoints + expected lost work and restart per failure
        return c / t + (t / 2 + r) / mtbf_min

    best = math.sqrt(2 * c * mtbf_min)
    failures = a.job_days * 24 / cluster_mtbf_h

    print(f"Cluster MTBF:            {cluster_mtbf_h:.2f} h ({mtbf_min:.0f} min)")
    print(f"Expected failures:       {failures:.0f} over {a.job_days:g} days")
    print(f"Optimal interval:        {best:.1f} min (Young/Daly approximation)")
    print(f"Overhead at optimum:     {overhead(best) * 100:.1f}% of wall-clock time")
    if a.interval_minutes:
        print(f"Overhead at {a.interval_minutes:g} min:     {overhead(a.interval_minutes) * 100:.1f}%")
    if best > mtbf_min / 2:
        print("Note: interval is close to MTBF; the approximation becomes unreliable here.")

    print("\nInterval (min)  Overhead")
    for t in sorted({5, 15, 30, 60, 120, round(best)}):
        if t > 0:
            mark = "  <- near optimal" if t == round(best) else ""
            print(f"{t:>14}  {overhead(t) * 100:>7.1f}%{mark}")


if __name__ == "__main__":
    main()
