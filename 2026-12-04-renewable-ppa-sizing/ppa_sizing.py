#!/usr/bin/env python3
"""Estimate how much solar and wind capacity a data center would need to
match its annual electricity use on paper (annual-volume matching).

All defaults are rough public estimates, not vendor or site data.
"""
import argparse

HOURS_PER_YEAR = 8760


def main():
    p = argparse.ArgumentParser(description="Renewable PPA sizing for a data center")
    p.add_argument("--it-mw", type=float, default=100.0, help="average IT load in MW")
    p.add_argument("--pue", type=float, default=1.3, help="power usage effectiveness")
    p.add_argument("--solar-share", type=float, default=0.5,
                   help="fraction of annual energy from solar (rest from wind)")
    p.add_argument("--solar-cf", type=float, default=0.25,
                   help="solar capacity factor (estimate; ~0.15-0.30 by region)")
    p.add_argument("--wind-cf", type=float, default=0.35,
                   help="onshore wind capacity factor (estimate; ~0.25-0.45)")
    p.add_argument("--solar-acres-per-mw", type=float, default=6.0,
                   help="land per MW of utility solar (rough estimate)")
    p.add_argument("--ppa-price", type=float, default=50.0,
                   help="blended PPA price in $/MWh (rough estimate)")
    a = p.parse_args()

    if not 0 <= a.solar_share <= 1:
        p.error("--solar-share must be between 0 and 1")

    facility_mw = a.it_mw * a.pue
    annual_mwh = facility_mw * HOURS_PER_YEAR
    solar_mwh = annual_mwh * a.solar_share
    wind_mwh = annual_mwh - solar_mwh
    solar_mw = solar_mwh / (a.solar_cf * HOURS_PER_YEAR)
    wind_mw = wind_mwh / (a.wind_cf * HOURS_PER_YEAR)
    nameplate = solar_mw + wind_mw

    print(f"Facility load:          {facility_mw:,.1f} MW (IT {a.it_mw:,.1f} MW x PUE {a.pue})")
    print(f"Annual energy:          {annual_mwh / 1e6:,.3f} TWh")
    print(f"Solar capacity needed:  {solar_mw:,.0f} MW  (CF {a.solar_cf:.0%})")
    print(f"Wind capacity needed:   {wind_mw:,.0f} MW  (CF {a.wind_cf:.0%})")
    print(f"Total nameplate:        {nameplate:,.0f} MW "
          f"({nameplate / facility_mw:.1f}x the facility load)")
    print(f"Solar land (approx):    {solar_mw * a.solar_acres_per_mw:,.0f} acres")
    print(f"Annual PPA spend:       ${annual_mwh * a.ppa_price / 1e6:,.1f}M "
          f"at ${a.ppa_price:.0f}/MWh")
    print("Note: annual matching only. Hour-by-hour (24/7) matching needs "
          "storage or firm power on top of this.")


if __name__ == "__main__":
    main()
