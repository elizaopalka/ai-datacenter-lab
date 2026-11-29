#!/usr/bin/env python3
"""Estimate annual facility energy (via PUE) and water use (via WUE) for a data center."""
import argparse

HOURS_PER_YEAR = 8760
LITERS_PER_GALLON = 3.785


def main():
    p = argparse.ArgumentParser(description="PUE and WUE energy/water estimator (rough estimates).")
    p.add_argument("--it-mw", type=float, default=50.0, help="average IT load in MW (default 50)")
    p.add_argument("--pue", type=float, default=1.3, help="power usage effectiveness (default 1.3)")
    p.add_argument("--wue", type=float, default=1.8,
                   help="on-site water usage effectiveness, liters per IT kWh (default 1.8)")
    p.add_argument("--grid-water", type=float, default=0.0,
                   help="optional off-site water intensity of electricity, liters per kWh (default 0)")
    p.add_argument("--price", type=float, default=0.08, help="electricity price in $/kWh (default 0.08)")
    args = p.parse_args()

    if args.pue < 1.0:
        p.error("PUE cannot be below 1.0")

    it_kwh = args.it_mw * 1000 * HOURS_PER_YEAR
    facility_kwh = it_kwh * args.pue
    overhead_kwh = facility_kwh - it_kwh

    onsite_l = it_kwh * args.wue
    offsite_l = facility_kwh * args.grid_water
    total_l = onsite_l + offsite_l

    print(f"IT load:              {args.it_mw:,.1f} MW average")
    print(f"IT energy:            {it_kwh / 1e6:,.1f} GWh/yr")
    print(f"Facility energy:      {facility_kwh / 1e6:,.1f} GWh/yr (PUE {args.pue})")
    print(f"Cooling/overhead:     {overhead_kwh / 1e6:,.1f} GWh/yr "
          f"({overhead_kwh / facility_kwh:.0%} of total)")
    print(f"Electricity cost:     ${facility_kwh * args.price / 1e6:,.1f} M/yr")
    print(f"  of which overhead:  ${overhead_kwh * args.price / 1e6:,.1f} M/yr")
    print(f"On-site water:        {onsite_l / 1e6:,.1f} million L/yr "
          f"({onsite_l / LITERS_PER_GALLON / 1e6:,.1f} million gal)")
    if args.grid_water:
        print(f"Off-site grid water:  {offsite_l / 1e6:,.1f} million L/yr")
    print(f"Total water:          {total_l / 1e6:,.1f} million L/yr "
          f"(~{total_l / 365 / 1e3:,.0f} m3/day)")

    print("\nWhat-if: overhead energy at other PUE values")
    for pue in (1.1, 1.2, 1.4, 1.6):
        print(f"  PUE {pue:.1f}: {it_kwh * (pue - 1) / 1e6:,.1f} GWh/yr overhead")


if __name__ == "__main__":
    main()
