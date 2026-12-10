#!/usr/bin/env python3
"""Estimate job queue wait on a shared GPU cluster with the Erlang C (M/M/c) model."""
import argparse


def erlang_c(servers, load):
    """Probability an arriving job must wait (load = arrival_rate * mean_service)."""
    if load >= servers:
        return 1.0
    term, total = 1.0, 1.0  # k = 0 term of sum(load**k / k!)
    for k in range(1, servers):
        term *= load / k
        total += term
    last = term * load / servers  # load**c / c!
    wait_term = last * servers / (servers - load)
    return wait_term / (total + wait_term)


def stats(nodes, jobs_per_hour, job_hours):
    load = jobs_per_hour * job_hours
    util = load / nodes
    if util >= 1:
        return util, 1.0, float("inf")
    p_wait = erlang_c(nodes, load)
    mean_wait = p_wait * job_hours / (nodes - load)
    return util, p_wait, mean_wait


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--nodes", type=int, default=64, help="schedulable units (e.g. 8-GPU nodes)")
    p.add_argument("--jobs-per-hour", type=float, default=10.0, help="average job arrivals per hour")
    p.add_argument("--job-hours", type=float, default=5.0, help="average job run time in hours")
    p.add_argument("--target-wait-min", type=float, default=15.0, help="target mean wait in minutes")
    a = p.parse_args()

    util, p_wait, wait = stats(a.nodes, a.jobs_per_hour, a.job_hours)
    print(f"Offered load: {a.jobs_per_hour * a.job_hours:.1f} busy nodes on average")
    print(f"Cluster: {a.nodes} nodes, utilization {util:.0%}")
    if util >= 1:
        print("Queue is unstable: demand exceeds capacity, wait grows without bound.")
    else:
        print(f"Chance a job waits: {p_wait:.0%}   mean wait: {wait * 60:.1f} min")

    print(f"\n{'nodes':>6} {'util':>6} {'P(wait)':>8} {'mean wait':>10}")
    load = a.jobs_per_hour * a.job_hours
    start = max(1, int(load) + 1)
    found = None
    for n in range(start, start + 40):
        u, pw, w = stats(n, a.jobs_per_hour, a.job_hours)
        if found is None and w * 60 <= a.target_wait_min:
            found = n
        if n < start + 12 or n == found:
            print(f"{n:>6} {u:>6.0%} {pw:>8.0%} {w * 60:>8.1f} m")
    if found:
        print(f"\nSmallest cluster meeting a {a.target_wait_min:g} min mean wait: {found} nodes "
              f"({load / found:.0%} utilization)")
    else:
        print(f"\nNo size in the scanned range meets a {a.target_wait_min:g} min mean wait.")


if __name__ == "__main__":
    main()
