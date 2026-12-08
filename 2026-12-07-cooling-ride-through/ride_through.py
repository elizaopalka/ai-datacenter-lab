"""Estimate how long a data hall can run after its chillers stop."""
import argparse

WATER_KJ_PER_L_K = 4.18   # energy to warm one litre of water by 1 C
AIR_KJ_PER_M3_K = 1.2     # energy to warm one cubic metre of air by 1 C


def ride_through_s(capacity_kj_per_k, rise_c, heat_kw):
    """Seconds until a well-mixed thermal store warms by rise_c."""
    return float("inf") if heat_kw <= 0 else capacity_kj_per_k * rise_c / heat_kw


def show(seconds):
    if seconds == float("inf"):
        return "no heat"
    return f"{seconds:.0f} s" if seconds < 120 else f"{seconds / 60:.1f} min"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--it-kw", type=float, default=5000, help="IT load in kW")
    p.add_argument("--liquid-share", type=float, default=0.8,
                   help="fraction of heat removed by liquid (0 to 1)")
    p.add_argument("--loop-litres", type=float, default=20000,
                   help="water in the liquid cooling loop")
    p.add_argument("--air-m3", type=float, default=4000,
                   help="air volume of the data hall")
    p.add_argument("--water-rise", type=float, default=10,
                   help="allowed water temperature rise, C")
    p.add_argument("--air-rise", type=float, default=10,
                   help="allowed air temperature rise, C")
    p.add_argument("--restart-min", type=float, default=5,
                   help="minutes for chillers to return to full cooling")
    a = p.parse_args()
    if not 0 <= a.liquid_share <= 1:
        p.error("--liquid-share must be between 0 and 1")
    if min(a.it_kw, a.water_rise, a.air_rise) <= 0:
        p.error("--it-kw, --water-rise and --air-rise must be positive")
    if min(a.loop_litres, a.air_m3, a.restart_min) < 0:
        p.error("volumes and --restart-min cannot be negative")

    water_cap = a.loop_litres * WATER_KJ_PER_L_K
    air_cap = a.air_m3 * AIR_KJ_PER_M3_K
    need_s = a.restart_min * 60

    print(f"IT load {a.it_kw:,.0f} kW, {a.liquid_share:.0%} to liquid; "
          f"chillers back in {a.restart_min:g} min\n")
    print(f"{'GPU load':>8} {'Water loop':>12} {'Hall air':>12}  Survives restart?")
    for load in (1.0, 0.75, 0.5, 0.25, 0.1):
        heat = a.it_kw * load
        water = ride_through_s(water_cap, a.water_rise, heat * a.liquid_share)
        air = ride_through_s(air_cap, a.air_rise, heat * (1 - a.liquid_share))
        ok = "yes" if min(water, air) >= need_s else "no"
        print(f"{load:>8.0%} {show(water):>12} {show(air):>12}  {ok}")

    liquid_kj = a.it_kw * a.liquid_share * need_s
    extra = max(0, liquid_kj / (WATER_KJ_PER_L_K * a.water_rise) - a.loop_litres)
    print(f"\nExtra buffer water for the liquid side at full load: {extra:,.0f} litres")


if __name__ == "__main__":
    main()
