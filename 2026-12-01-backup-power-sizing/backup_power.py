#!/usr/bin/env python3
"""Rough UPS battery and backup generator sizing for an AI data hall.

All defaults are rough public estimates, not vendor specs.
"""
import argparse


def main():
    p = argparse.ArgumentParser(description="Estimate UPS battery and generator needs.")
    p.add_argument("--it-load-kw", type=float, default=5000, help="critical IT load in kW (default 5000 = 5 MW)")
    p.add_argument("--runtime-min", type=float, default=5, help="UPS ride-through time in minutes until generators take over")
    p.add_argument("--ups-eff", type=float, default=0.95, help="UPS inverter efficiency (0-1)")
    p.add_argument("--dod", type=float, default=0.8, help="usable depth of discharge of the battery (0-1)")
    p.add_argument("--aging", type=float, default=1.25, help="oversize factor for battery aging / end-of-life capacity")
    p.add_argument("--pue", type=float, default=1.3, help="facility PUE; cooling etc. must also run on generators")
    p.add_argument("--power-factor", type=float, default=0.9, help="generator load power factor")
    p.add_argument("--gen-mw", type=float, default=2.5, help="rating of one generator in MW (kW electrical)")
    p.add_argument("--redundant", type=int, default=1, help="extra generators for redundancy (N+x)")
    p.add_argument("--fuel-hours", type=float, default=48, help="hours of on-site fuel to store")
    p.add_argument("--fuel-l-per-kwh", type=float, default=0.27, help="diesel use in litres per kWh generated (rough)")
    a = p.parse_args()

    # UPS batteries carry only the IT load (cooling usually rides on thermal inertia briefly).
    battery_out_kwh = a.it_load_kw * a.runtime_min / 60
    battery_nameplate_kwh = battery_out_kwh / a.ups_eff / a.dod * a.aging

    # Generators carry the whole facility.
    facility_kw = a.it_load_kw * a.pue
    facility_kva = facility_kw / a.power_factor
    gen_kw = a.gen_mw * 1000
    n_needed = -(-facility_kw // gen_kw)  # ceiling division
    n_total = int(n_needed) + a.redundant

    fuel_l = facility_kw * a.fuel_hours * a.fuel_l_per_kwh

    print(f"IT load:                 {a.it_load_kw:,.0f} kW")
    print(f"Facility load (PUE {a.pue}):  {facility_kw:,.0f} kW  (~{facility_kva:,.0f} kVA)")
    print()
    print("UPS battery")
    print(f"  Energy delivered:      {battery_out_kwh:,.0f} kWh over {a.runtime_min:g} min")
    print(f"  Nameplate needed:      {battery_nameplate_kwh:,.0f} kWh "
          f"(after {a.ups_eff:.0%} eff, {a.dod:.0%} DoD, x{a.aging} aging)")
    print()
    print("Generators")
    print(f"  Units of {a.gen_mw:g} MW:        {int(n_needed)} needed + {a.redundant} redundant = {n_total}")
    print(f"  Installed capacity:    {n_total * a.gen_mw:,.1f} MW")
    print(f"  Fuel for {a.fuel_hours:g} h:        {fuel_l:,.0f} L (~{fuel_l / 1000:,.0f} m^3) at full load")
    print("\nEstimates only; real designs depend on equipment, codes and site.")


if __name__ == "__main__":
    main()
