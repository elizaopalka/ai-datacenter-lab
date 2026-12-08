#!/usr/bin/env python3
"""Estimate yearly free-cooling hours at different cooling-water temperatures."""
import argparse
import math

HOURS = 8760


def outdoor_temp(hour, mean, seasonal, daily):
    """Simple synthetic climate: a yearly wave plus a daily wave (deg C).

    Hour 0 is midnight on January 1; coldest in mid January and at 4 AM.
    """
    year = -seasonal * math.cos(2 * math.pi * (hour - 15 * 24) / HOURS)
    day = -daily * math.cos(2 * math.pi * (hour % 24 - 4) / 24)
    return mean + year + day


def free_fraction(outdoor, supply, delta_t, approach):
    """Share of the heat a dry cooler can reject without a chiller (0 to 1)."""
    coldest_water = outdoor + approach
    return_temp = supply + delta_t
    return max(0.0, min(1.0, (return_temp - coldest_water) / delta_t))


def simulate(supply, args):
    full = partial = none = 0
    chiller_mwh = 0.0
    for hour in range(HOURS):
        temp = outdoor_temp(hour, args.mean, args.seasonal, args.daily)
        frac = free_fraction(temp, supply, args.delta_t, args.approach)
        if frac >= 1:
            full += 1
        elif frac > 0:
            partial += 1
        else:
            none += 1
        chiller_mwh += args.heat_mw * (1 - frac) / args.cop
    return full, partial, none, chiller_mwh


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--heat-mw", type=float, default=20, help="heat to reject, MW")
    p.add_argument("--mean", type=float, default=13, help="mean outdoor temp, C")
    p.add_argument("--seasonal", type=float, default=12, help="summer/winter swing, +/- C")
    p.add_argument("--daily", type=float, default=5, help="day/night swing, +/- C")
    p.add_argument("--approach", type=float, default=8,
                   help="how far above outdoor air the dry cooler leaves the water, C")
    p.add_argument("--delta-t", type=float, default=10, help="water temperature rise, C")
    p.add_argument("--cop", type=float, default=5, help="chiller heat moved per unit power")
    p.add_argument("--price", type=float, default=70, help="electricity price, $/MWh")
    p.add_argument("--supply", type=float, nargs="+", default=[18, 24, 30, 35, 40],
                   help="cooling water supply temperatures to compare, C")
    args = p.parse_args()
    if min(args.heat_mw, args.delta_t, args.cop) <= 0 or min(args.approach, args.price) < 0:
        p.error("heat, delta-t and cop must be positive; approach and price not negative")

    print(f"Heat load {args.heat_mw:g} MW, outdoor {args.mean:g} C mean "
          f"(+/-{args.seasonal:g} seasonal, +/-{args.daily:g} daily)\n")
    print(f"{'Supply C':>8} {'Free h':>8} {'Partial h':>10} {'Chiller h':>10} "
          f"{'Chiller MWh':>12} {'Cost $/yr':>12}")
    for supply in args.supply:
        full, partial, none, mwh = simulate(supply, args)
        print(f"{supply:>8g} {full:>8,} {partial:>10,} {none:>10,} "
              f"{mwh:>12,.0f} {mwh * args.price:>12,.0f}")


if __name__ == "__main__":
    main()
