#!/usr/bin/env python3
"""Estimate how long a ring all-reduce of gradients takes per training step."""
import argparse


def ring_allreduce_seconds(size_bytes, gpus, link_gbps, efficiency, latency_us):
    """Classic ring all-reduce cost model.

    Each GPU sends (and receives) 2 * (N - 1) / N * S bytes in 2 * (N - 1)
    steps, so time = bandwidth term + latency term.
    """
    if gpus < 2:
        return 0.0
    bytes_per_sec = link_gbps * 1e9 / 8 * efficiency
    traffic = 2 * (gpus - 1) / gpus * size_bytes
    return traffic / bytes_per_sec + 2 * (gpus - 1) * latency_us * 1e-6


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--params-billion", type=float, default=7.0,
                   help="model parameters in billions (default 7)")
    p.add_argument("--bytes-per-grad", type=float, default=2.0,
                   help="bytes per gradient value: 2 for bf16, 4 for fp32")
    p.add_argument("--gpus", type=int, default=64,
                   help="GPUs in the data-parallel ring (default 64)")
    p.add_argument("--link-gbps", type=float, default=400.0,
                   help="network bandwidth per GPU in Gb/s (default 400)")
    p.add_argument("--efficiency", type=float, default=0.8,
                   help="share of link speed actually achieved (default 0.8)")
    p.add_argument("--latency-us", type=float, default=5.0,
                   help="per-hop latency in microseconds (default 5)")
    p.add_argument("--compute-seconds", type=float, default=2.0,
                   help="forward+backward time per step, for comparison")
    a = p.parse_args()

    size = a.params_billion * 1e9 * a.bytes_per_grad
    print(f"Gradient size: {size / 1e9:.1f} GB "
          f"({a.params_billion:g}B params x {a.bytes_per_grad:g} bytes)")
    print(f"Ring of {a.gpus} GPUs, {a.efficiency:.0%} link efficiency, "
          f"compute {a.compute_seconds:g} s/step\n")

    print(f"{'Link Gb/s':>10} {'All-reduce s':>13} {'Comm/compute':>13} "
          f"{'Step s (no overlap)':>20}")
    speeds = sorted({100.0, 200.0, 400.0, 800.0, a.link_gbps})
    for gbps in speeds:
        t = ring_allreduce_seconds(size, a.gpus, gbps, a.efficiency, a.latency_us)
        mark = "  <- selected" if gbps == a.link_gbps else ""
        print(f"{gbps:>10g} {t:>13.2f} {t / a.compute_seconds:>12.0%} "
              f"{a.compute_seconds + t:>20.2f}{mark}")

    t = ring_allreduce_seconds(size, a.gpus, a.link_gbps, a.efficiency, a.latency_us)
    if t <= a.compute_seconds:
        print("\nCommunication fits inside compute time, so it can be hidden "
              "if overlapped with the backward pass.")
    else:
        print(f"\nCommunication exceeds compute by {t - a.compute_seconds:.2f} s; "
              "even perfect overlap leaves the GPUs waiting on the network.")


if __name__ == "__main__":
    main()
