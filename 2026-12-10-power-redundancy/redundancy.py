#!/usr/bin/env python3
"""Compare N, N+1, N+2 and 2N power redundancy for a data hall.

Each power module (UPS, generator, etc.) is treated as independently
available with the same probability. Defaults are rough estimates.
"""
import argparse
import math

HOURS_PER_YEAR = 8760


def at_least_k_of_n(k, n, a):
    """Probability that at least k of n independent units are up."""
    return sum(math.comb(n, i) * a**i * (1 - a) ** (n - i) for i in range(k, n + 1))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--load-mw", type=float, default=20.0, help="critical IT load (MW)")
    p.add_argument("--module-mw", type=float, default=2.5, help="capacity of one module (MW)")
    p.add_argument("--availability", type=float, default=0.999,
                   help="availability of one module, 0-1 (estimate)")
    p.add_argument("--module-cost-m", type=float, default=1.5,
                   help="installed cost per module, $M (estimate)")
    args = p.parse_args()

    if not 0 < args.availability < 1:
        p.error("--availability must be between 0 and 1")
    n = math.ceil(args.load_mw / args.module_mw)
    a = args.availability

    # 2N: two independent paths of N modules; load survives if either path is fully up.
    path_up = a**n
    designs = [
        ("N", n, at_least_k_of_n(n, n, a)),
        ("N+1", n + 1, at_least_k_of_n(n, n + 1, a)),
        ("N+2", n + 2, at_least_k_of_n(n, n + 2, a)),
        ("2N", 2 * n, 1 - (1 - path_up) ** 2),
    ]

    print(f"Load {args.load_mw:g} MW, module {args.module_mw:g} MW -> N = {n} modules")
    print(f"Module availability {a:.4%} (estimate)\n")
    print(f"{'Design':<6} {'Modules':>8} {'Cost $M':>8} {'Availability':>14} "
          f"{'Short hrs/yr':>13} {'Nines':>6}")
    for name, units, avail in designs:
        short = (1 - avail) * HOURS_PER_YEAR
        nines = -math.log10(1 - avail) if avail < 1 else float("inf")
        print(f"{name:<6} {units:>8} {units * args.module_cost_m:>8.1f} "
              f"{avail:>14.8%} {short:>13.3f} {nines:>6.1f}")
    print("\nShort hrs/yr = expected hours per year with too few modules up.")
    print("Assumes independent failures; real common-mode faults make every design worse.")


if __name__ == "__main__":
    main()
