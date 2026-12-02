#!/usr/bin/env python3
"""Rough data center construction cost and annualized cost-per-kW estimator.

All defaults are rough public estimates for planning intuition only.
"""
import argparse

# Rough share of facility capex by category (estimates, sums to 1.0).
SPLIT = {
    "electrical (substation, switchgear, UPS, generators)": 0.42,
    "mechanical (chillers, CDUs, pumps, air handling)": 0.23,
    "building shell and core": 0.18,
    "site work, fit-out, fees and other": 0.17,
}


def capital_recovery_factor(rate, years):
    """Fraction of the capex paid back each year, like a mortgage payment."""
    if rate == 0:
        return 1 / years
    return rate * (1 + rate) ** years / ((1 + rate) ** years - 1)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--it-mw", type=float, default=100, help="critical IT load in MW")
    p.add_argument("--cost-per-mw", type=float, default=11.0,
                   help="facility capex in $M per MW of IT load (estimate)")
    p.add_argument("--liquid-premium", type=float, default=0.10,
                   help="extra cost fraction for liquid cooling (0 for air-only)")
    p.add_argument("--land-musd", type=float, default=20, help="land cost in $M")
    p.add_argument("--life-years", type=float, default=20, help="facility life")
    p.add_argument("--rate", type=float, default=0.08, help="annual cost of capital")
    p.add_argument("--occupancy", type=float, default=0.85,
                   help="fraction of IT capacity actually leased/used")
    a = p.parse_args()

    facility = a.it_mw * a.cost_per_mw * (1 + a.liquid_premium)
    total = facility + a.land_musd

    print(f"IT load:              {a.it_mw:,.0f} MW")
    print(f"Facility capex:       ${facility:,.0f}M "
          f"(${facility / a.it_mw:,.1f}M per MW)")
    for name, share in SPLIT.items():
        print(f"  {name:<52} ${facility * share:,.0f}M")
    print(f"Land:                 ${a.land_musd:,.0f}M")
    print(f"Total capex:          ${total:,.0f}M")

    crf = capital_recovery_factor(a.rate, a.life_years)
    annual = total * 1e6 * crf
    used_kw = a.it_mw * 1000 * a.occupancy
    per_kw_month = annual / used_kw / 12
    print(f"\nAnnualized capex:     ${annual / 1e6:,.1f}M/year "
          f"({a.life_years:.0f} yrs at {a.rate:.0%})")
    print(f"Capex per used kW:    ${per_kw_month:,.0f} per kW-month "
          f"at {a.occupancy:.0%} occupancy")
    print("\nExcludes GPUs/servers, power, staff and maintenance. Rough estimates only.")


if __name__ == "__main__":
    main()
