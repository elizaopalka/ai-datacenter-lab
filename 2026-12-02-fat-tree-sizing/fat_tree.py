#!/usr/bin/env python3
"""Size a non-blocking fat-tree (Clos) network for a GPU cluster.

Counts switches, links and optical transceivers for a 2- or 3-tier fat tree
built from identical switches. Defaults are rough illustrative values.
"""
import argparse
import math


def main():
    p = argparse.ArgumentParser(description="Fat-tree network sizing for GPU clusters")
    p.add_argument("--gpus", type=int, default=4096, help="number of GPUs in the cluster")
    p.add_argument("--nics-per-gpu", type=int, default=1,
                   help="backend network ports per GPU (commonly 1)")
    p.add_argument("--radix", type=int, default=64,
                   help="ports per switch (e.g. 64 for a 64-port switch)")
    p.add_argument("--host-optics", action="store_true",
                   help="also count optics on GPU-to-leaf links (default assumes copper/DAC)")
    a = p.parse_args()

    if a.radix < 4 or a.radix % 2:
        p.error("--radix must be an even number >= 4")
    k = a.radix
    hosts = a.gpus * a.nics_per_gpu
    half = k // 2
    max2, max3 = k * k // 2, k ** 3 // 4

    leaves = math.ceil(hosts / half)
    if hosts <= max2:
        tiers = 2
        spines = math.ceil(leaves * half / k)
        switches = {"leaf": leaves, "spine": spines}
        fabric_links = leaves * half
    elif hosts <= max3:
        tiers = 3
        aggs = leaves
        cores = math.ceil(aggs * half / k)
        switches = {"leaf": leaves, "aggregation": aggs, "core": cores}
        fabric_links = leaves * half + aggs * half
    else:
        p.error(f"{hosts} endpoints exceeds a 3-tier fat tree of radix {k} "
                f"(max {max3}); use a larger radix")

    total_sw = sum(switches.values())
    optics = 2 * fabric_links + (2 * hosts if a.host_optics else 0)

    print(f"Endpoints (GPU ports):  {hosts:,}")
    print(f"Switch radix:           {k} ports")
    print(f"Capacity: 2-tier {max2:,} | 3-tier {max3:,} endpoints")
    print(f"Tiers needed:           {tiers}")
    for name, n in switches.items():
        print(f"  {name:<12} switches: {n:,}")
    print(f"Total switches:         {total_sw:,}")
    print(f"Host links:             {hosts:,}")
    print(f"Switch-to-switch links: {fabric_links:,}")
    print(f"Optical transceivers:   {optics:,} (estimate, 2 per optical link)")
    print(f"Switches per 1k GPUs:   {total_sw / a.gpus * 1000:.1f}")


if __name__ == "__main__":
    main()
