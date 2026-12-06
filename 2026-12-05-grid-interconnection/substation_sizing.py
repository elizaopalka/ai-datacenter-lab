#!/usr/bin/env python3
"""Estimate grid interconnection request and substation transformer count
for an AI data center. All defaults are rough public estimates."""
import argparse
import math


def main():
    p = argparse.ArgumentParser(description="Grid interconnection and substation sizing estimator")
    p.add_argument("--it-mw", type=float, default=100.0, help="critical IT load in MW (default 100)")
    p.add_argument("--pue", type=float, default=1.3, help="peak PUE / design facility overhead (default 1.3)")
    p.add_argument("--power-factor", type=float, default=0.95, help="site power factor (default 0.95)")
    p.add_argument("--growth", type=float, default=0.15, help="headroom for future growth, fraction (default 0.15)")
    p.add_argument("--xfmr-mva", type=float, default=80.0, help="nameplate rating of one main transformer in MVA (default 80)")
    p.add_argument("--max-loading", type=float, default=0.8, help="max planned loading per transformer, fraction (default 0.8)")
    p.add_argument("--redundancy", type=int, default=1, help="spare transformers, e.g. 1 for N+1 (default 1)")
    p.add_argument("--kv", type=float, default=230.0, help="transmission voltage in kV (default 230)")
    p.add_argument("--load-factor", type=float, default=0.8, help="average / peak load over a year (default 0.8)")
    a = p.parse_args()

    facility_mw = a.it_mw * a.pue
    request_mw = facility_mw * (1 + a.growth)
    request_mva = request_mw / a.power_factor
    usable_mva = a.xfmr_mva * a.max_loading
    n_needed = math.ceil(request_mva / usable_mva)
    n_total = n_needed + a.redundancy
    # Three-phase line current: I = S / (sqrt(3) * V)
    amps = request_mva * 1e6 / (math.sqrt(3) * a.kv * 1e3)
    annual_gwh = facility_mw * a.load_factor * 8760 / 1000
    homes = annual_gwh * 1e6 / 10_500  # ~10,500 kWh/yr per US home (EIA-style estimate)

    print("Grid interconnection estimate (rough)")
    print(f"  IT load                    {a.it_mw:10.1f} MW")
    print(f"  Facility peak (x PUE)      {facility_mw:10.1f} MW")
    print(f"  Request incl. growth       {request_mw:10.1f} MW")
    print(f"  Apparent power             {request_mva:10.1f} MVA  (PF {a.power_factor})")
    print(f"  Usable per transformer     {usable_mva:10.1f} MVA  ({a.xfmr_mva:.0f} MVA at {a.max_loading:.0%})")
    print(f"  Transformers               {n_needed} needed + {a.redundancy} spare = {n_total}")
    print(f"  Line current at {a.kv:.0f} kV     {amps:10.0f} A")
    print(f"  Annual energy              {annual_gwh:10.1f} GWh  (load factor {a.load_factor})")
    print(f"  ~US homes equivalent       {homes:10,.0f}")


if __name__ == "__main__":
    main()
