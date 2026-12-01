#!/usr/bin/env python3
"""Estimate the air or liquid flow needed to remove heat from a rack.

Uses the basic heat balance Q = m_dot * cp * dT for each coolant and
compares how much air vs water you would need to move at a given rack power.
"""
import argparse

# Approximate fluid properties near room temperature.
AIR_DENSITY = 1.2       # kg/m^3
AIR_CP = 1005.0         # J/(kg*K)
WATER_DENSITY = 997.0   # kg/m^3
WATER_CP = 4186.0       # J/(kg*K)
M3S_TO_CFM = 2118.88    # cubic feet per minute per m^3/s


def flow_m3s(heat_w, density, cp, delta_t):
    """Volumetric flow (m^3/s) needed to carry heat_w at a temperature rise delta_t."""
    return heat_w / (density * cp * delta_t)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--rack-kw", type=float, nargs="+", default=[10, 40, 80, 130],
                   help="rack IT power(s) in kW (default: 10 40 80 130)")
    p.add_argument("--air-dt", type=float, default=12.0,
                   help="air temperature rise across the rack in C (default 12)")
    p.add_argument("--water-dt", type=float, default=10.0,
                   help="liquid temperature rise in C (default 10)")
    p.add_argument("--liquid-share", type=float, default=0.8,
                   help="fraction of heat captured by direct liquid cooling (default 0.8)")
    p.add_argument("--max-air-cfm", type=float, default=3000.0,
                   help="rough practical airflow limit per rack in CFM (default 3000)")
    a = p.parse_args()
    if a.air_dt <= 0 or a.water_dt <= 0 or not 0 <= a.liquid_share <= 1:
        p.error("temperature rises must be > 0 and liquid-share in [0, 1]")

    print(f"Air dT={a.air_dt} C, liquid dT={a.water_dt} C, "
          f"liquid share={a.liquid_share:.0%}, air limit ~{a.max_air_cfm:.0f} CFM\n")
    hdr = f"{'Rack kW':>8} {'All-air CFM':>12} {'Air OK?':>8} {'Hybrid air CFM':>15} {'Liquid L/min':>13}"
    print(hdr)
    print("-" * len(hdr))
    for kw in a.rack_kw:
        w = kw * 1000
        all_air = flow_m3s(w, AIR_DENSITY, AIR_CP, a.air_dt) * M3S_TO_CFM
        ok = "yes" if all_air <= a.max_air_cfm else "no"
        hyb_air = flow_m3s(w * (1 - a.liquid_share), AIR_DENSITY, AIR_CP, a.air_dt) * M3S_TO_CFM
        liq_lpm = flow_m3s(w * a.liquid_share, WATER_DENSITY, WATER_CP, a.water_dt) * 60000
        print(f"{kw:>8.0f} {all_air:>12,.0f} {ok:>8} {hyb_air:>15,.0f} {liq_lpm:>13,.1f}")

    ratio = (WATER_DENSITY * WATER_CP) / (AIR_DENSITY * AIR_CP)
    print(f"\nPer unit volume and degree, water carries ~{ratio:,.0f}x more heat than air.")
    print("Estimates only: real designs depend on fans, pressure drop and rack layout.")


if __name__ == "__main__":
    main()
