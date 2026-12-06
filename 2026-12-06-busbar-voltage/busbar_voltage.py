#!/usr/bin/env python3
"""Compare rack DC distribution voltages: current, copper and resistive loss.

For the same power, a higher voltage means less current (I = P / V). The script
reports the copper needed at a chosen current density, and the loss if every
voltage used one identical busbar. Defaults are rough estimates.
"""
import argparse

COPPER_KG_M3 = 8960
RHO_20C = 1.72e-8      # copper resistivity at 20 C, ohm-metres
TEMP_COEFF = 0.0039    # fractional resistivity increase per degree C


def positive(text):
    value = float(text)
    if value <= 0:
        raise argparse.ArgumentTypeError("must be greater than zero")
    return value


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--rack-kw", type=positive, default=120, help="rack DC load, kW")
    p.add_argument("--length-m", type=positive, default=2, help="one-way busbar length, m")
    p.add_argument("--density", type=positive, default=2, help="design current density, A/mm2")
    p.add_argument("--fixed-mm2", type=positive, default=1000,
                   help="cross-section per conductor for the same-busbar comparison, mm2")
    p.add_argument("--temp-c", type=float, default=70, help="copper temperature, C")
    p.add_argument("--voltages", default="12,54,400,800", help="comma-separated volts DC")
    a = p.parse_args()

    rho = RHO_20C * (1 + TEMP_COEFF * (a.temp_c - 20))
    path_m = 2 * a.length_m  # out and back
    fixed_r = rho * path_m / (a.fixed_mm2 * 1e-6)

    print(f"{a.rack_kw:g} kW rack, {a.length_m:g} m busbar, copper at {a.temp_c:g} C\n")
    print(f"{'':>6} {'':>9} |{'sized at ' + format(a.density, 'g') + ' A/mm2':^32}|"
          f"{'same ' + format(a.fixed_mm2, 'g') + ' mm2 bar':^22}")
    print(f"{'volts':>6} {'amps':>9} |{'mm2':>9} {'copper kg':>10} {'loss W':>10} "
          f"|{'loss W':>10} {'% of load':>10}")
    for v in (positive(x) for x in a.voltages.split(",")):
        amps = a.rack_kw * 1000 / v
        mm2 = amps / a.density
        kg = mm2 * 1e-6 * path_m * COPPER_KG_M3
        loss = amps ** 2 * rho * path_m / (mm2 * 1e-6)
        fixed_loss = amps ** 2 * fixed_r
        print(f"{v:>6g} {amps:>9,.0f} |{mm2:>9,.0f} {kg:>10.1f} {loss:>10,.0f} "
              f"|{fixed_loss:>10,.0f} {100 * fixed_loss / (a.rack_kw * 1000):>9.3f}%")


if __name__ == "__main__":
    main()
