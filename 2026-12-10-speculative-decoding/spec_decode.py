#!/usr/bin/env python3
"""Estimate the speedup from speculative decoding.

A small "draft" model proposes `gamma` tokens; the large "target" model checks
them all in one forward pass. Each draft token is accepted with probability
`alpha` (assumed independent). Formulas follow Leviathan et al. (2023),
"Fast Inference from Transformers via Speculative Decoding".
"""
import argparse


def expected_tokens(alpha, gamma):
    """Expected tokens produced per target-model verification step."""
    if alpha >= 1.0:
        return gamma + 1
    return (1 - alpha ** (gamma + 1)) / (1 - alpha)


def speedup(alpha, gamma, cost_ratio):
    """Wall-clock speedup vs. plain decoding with the target model alone.

    cost_ratio = time of one draft forward pass / time of one target pass.
    """
    return expected_tokens(alpha, gamma) / (gamma * cost_ratio + 1)


def main():
    p = argparse.ArgumentParser(description="Speculative decoding speedup estimator")
    p.add_argument("--alpha", type=float, default=0.7,
                   help="draft token acceptance rate, 0-1 (default 0.7, rough estimate)")
    p.add_argument("--cost-ratio", type=float, default=0.05,
                   help="draft pass time / target pass time (default 0.05)")
    p.add_argument("--max-gamma", type=int, default=10,
                   help="largest number of draft tokens per step to try (default 10)")
    p.add_argument("--base-tps", type=float, default=40.0,
                   help="baseline tokens/s per stream without speculation (default 40)")
    a = p.parse_args()

    if not 0 <= a.alpha <= 1 or a.cost_ratio < 0 or a.max_gamma < 1:
        p.error("need 0 <= alpha <= 1, cost-ratio >= 0, max-gamma >= 1")

    print(f"alpha={a.alpha}  cost_ratio={a.cost_ratio}  baseline={a.base_tps:.0f} tok/s\n")
    print(f"{'gamma':>5} {'tok/step':>9} {'speedup':>8} {'tok/s':>8} {'extra target compute':>21}")
    best = (0, 1.0)
    for g in range(1, a.max_gamma + 1):
        tok = expected_tokens(a.alpha, g)
        s = speedup(a.alpha, g, a.cost_ratio)
        # Target model scores g+1 positions per step but keeps only `tok` of them.
        waste = (g + 1) / tok
        print(f"{g:>5} {tok:>9.2f} {s:>7.2f}x {a.base_tps * s:>8.1f} {waste:>20.2f}x")
        if s > best[1]:
            best = (g, s)

    if best[0]:
        print(f"\nBest gamma: {best[0]} -> {best[1]:.2f}x faster per stream (estimate).")
    else:
        print("\nNo speedup: the draft model is too slow or too often rejected.")
    print("Note: extra target compute shows how many positions are verified per kept token;")
    print("it matters when the GPU is compute-bound (large batches), not memory-bound.")


if __name__ == "__main__":
    main()
