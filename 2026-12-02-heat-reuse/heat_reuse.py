#!/usr/bin/env python3
"""Estimate how much data center waste heat could feed a district heating network.

All defaults are rough public estimates, not measurements of any real site.
"""
import argparse

HOURS_PER_YEAR = 8760


def main():
    p = argparse.ArgumentParser(description="Data center heat reuse estimator")
    p.add_argument("--it-mw", type=float, default=20.0, help="average IT load in MW")
    p.add_argument("--capture", type=float, default=0.7,
                   help="fraction of IT heat captured at usable temperature (liquid cooling ~0.6-0.8)")
    p.add_argument("--cop", type=float, default=3.5,
                   help="heat pump coefficient of performance lifting ~40C to ~70C")
    p.add_argument("--utilization", type=float, default=0.5,
                   help="fraction of the year the network can absorb the heat (seasonal demand)")
    p.add_argument("--home-mwh", type=float, default=12.0,
                   help="annual heat demand per home in MWh (estimate for a cold-climate home)")
    p.add_argument("--gas-kg-per-kwh", type=float, default=0.2,
                   help="CO2 from gas boiler heat, kg per kWh of heat delivered (estimate)")
    p.add_argument("--grid-kg-per-kwh", type=float, default=0.2,
                   help="CO2 intensity of electricity for the heat pump, kg per kWh")
    a = p.parse_args()

    if a.cop <= 1:
        p.error("--cop must be greater than 1")

    captured_mw = a.it_mw * a.capture
    # Heat pump: delivered = source heat + compressor work, and delivered = COP * work
    hp_work_mw = captured_mw / (a.cop - 1)
    delivered_mw = captured_mw + hp_work_mw

    hours = HOURS_PER_YEAR * a.utilization
    delivered_mwh = delivered_mw * hours
    hp_mwh = hp_work_mw * hours
    homes = delivered_mwh / a.home_mwh

    gas_t = delivered_mwh * 1000 * a.gas_kg_per_kwh / 1000
    hp_t = hp_mwh * 1000 * a.grid_kg_per_kwh / 1000
    net_t = gas_t - hp_t

    print(f"IT load:                   {a.it_mw:,.1f} MW")
    print(f"Heat captured:             {captured_mw:,.1f} MW ({a.capture:.0%} of IT heat)")
    print(f"Heat pump electricity:     {hp_work_mw:,.1f} MW (COP {a.cop})")
    print(f"Heat delivered to network: {delivered_mw:,.1f} MW")
    print(f"Hours used per year:       {hours:,.0f} ({a.utilization:.0%} of the year)")
    print(f"Annual heat delivered:     {delivered_mwh:,.0f} MWh")
    print(f"Homes heated (approx):     {homes:,.0f}")
    print(f"CO2 avoided vs gas:        {gas_t:,.0f} t")
    print(f"CO2 from heat pump power:  {hp_t:,.0f} t")
    print(f"Net CO2 avoided:           {net_t:,.0f} t/year")


if __name__ == "__main__":
    main()
