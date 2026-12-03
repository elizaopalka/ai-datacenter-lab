#!/usr/bin/env python3
"""Rack power density planner.

Given a number of GPU servers, how much power each one draws, and how much
power (and space) a rack can supply, estimate how many racks you need, how
full each rack is, and how much floor space the cluster takes.

All defaults are rough public estimates, not vendor specifications.
"""
import argparse
import math


def plan(servers, server_kw, rack_kw, server_u, rack_u, overhead_kw, m2_per_rack):
    by_power = int((rack_kw - overhead_kw) // server_kw)
    by_space = rack_u // server_u
    per_rack = min(by_power, by_space)
    if per_rack < 1:
        raise SystemExit("A single server does not fit in one rack's power or space budget.")
    racks = math.ceil(servers / per_rack)
    it_kw = servers * server_kw + racks * overhead_kw
    return {
        "servers per rack": per_rack,
        "limited by": "power" if by_power < by_space else "space",
        "racks needed": racks,
        "avg rack load (kW)": it_kw / racks,
        "rack power used (%)": 100 * it_kw / (racks * rack_kw),
        "total IT load (MW)": it_kw / 1000,
        "floor area (m^2)": racks * m2_per_rack,
        "power density (kW/m^2)": it_kw / (racks * m2_per_rack),
    }


def main():
    p = argparse.ArgumentParser(description="Estimate racks and floor space for a GPU cluster.")
    p.add_argument("--servers", type=int, default=128, help="number of GPU servers (default 128, ~1024 GPUs at 8/server)")
    p.add_argument("--server-kw", type=float, default=10.0, help="peak draw per 8-GPU server in kW (rough estimate)")
    p.add_argument("--rack-kw", type=float, default=40.0, help="power budget per rack in kW")
    p.add_argument("--server-u", type=int, default=8, help="rack units per server")
    p.add_argument("--rack-u", type=int, default=42, help="usable rack units per rack")
    p.add_argument("--overhead-kw", type=float, default=1.0, help="switches/PDUs/fans per rack in kW")
    p.add_argument("--m2-per-rack", type=float, default=2.5, help="floor area per rack incl. aisle share (m^2)")
    a = p.parse_args()

    result = plan(a.servers, a.server_kw, a.rack_kw, a.server_u, a.rack_u, a.overhead_kw, a.m2_per_rack)
    print(f"Plan for {a.servers} servers at {a.server_kw} kW in {a.rack_kw} kW racks")
    for k, v in result.items():
        print(f"  {k:<24} {v:,.2f}" if isinstance(v, float) else f"  {k:<24} {v}")

    print("\nRacks needed at other rack power budgets:")
    for kw in (15, 30, 40, 60, 100, 130):
        try:
            r = plan(a.servers, a.server_kw, kw, a.server_u, a.rack_u, a.overhead_kw, a.m2_per_rack)
            print(f"  {kw:>4} kW/rack -> {r['racks needed']:>4} racks, {r['floor area (m^2)']:>7,.0f} m^2 ({r['limited by']}-limited)")
        except SystemExit:
            print(f"  {kw:>4} kW/rack -> cannot fit one server")


if __name__ == "__main__":
    main()
