#!/usr/bin/env python3
"""Estimate how many good AI accelerator dies come out of one silicon wafer.

Uses the common dies-per-wafer approximation and two textbook yield models
(Poisson and Murphy). All defaults are rough public estimates, not vendor data.
"""
import argparse
import math


def dies_per_wafer(wafer_mm, die_mm2):
    """Gross dies: wafer area / die area, minus a correction for edge loss."""
    r = wafer_mm / 2
    return int(math.pi * r * r / die_mm2 - math.pi * wafer_mm / math.sqrt(2 * die_mm2))


def poisson_yield(die_mm2, d0_per_cm2):
    return math.exp(-(die_mm2 / 100) * d0_per_cm2)


def murphy_yield(die_mm2, d0_per_cm2):
    ad = (die_mm2 / 100) * d0_per_cm2
    return 1.0 if ad == 0 else ((1 - math.exp(-ad)) / ad) ** 2


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--wafer-mm", type=float, default=300, help="wafer diameter in mm")
    p.add_argument("--die-mm2", type=float, default=800, help="die area in mm^2 (large AI GPUs are near the ~850 mm^2 reticle limit)")
    p.add_argument("--defect-density", type=float, default=0.1, help="defects per cm^2 (rough estimate for a mature node)")
    p.add_argument("--wafer-cost", type=float, default=17000, help="wafer price in USD (rough public estimate for a leading-edge node)")
    p.add_argument("--dies-per-package", type=int, default=2, help="compute dies per finished accelerator")
    args = p.parse_args()

    gross = dies_per_wafer(args.wafer_mm, args.die_mm2)
    if gross <= 0:
        p.error("die is too large for this wafer")

    print(f"Wafer: {args.wafer_mm:.0f} mm, die: {args.die_mm2:.0f} mm^2, "
          f"D0: {args.defect_density} /cm^2, wafer cost: ${args.wafer_cost:,.0f}")
    print(f"Gross dies per wafer (estimate): {gross}\n")
    print(f"{'Model':<8}{'Yield':>8}{'Good dies':>11}{'$/good die':>12}{'Accels/wafer':>14}")
    for name, fn in (("Poisson", poisson_yield), ("Murphy", murphy_yield)):
        y = fn(args.die_mm2, args.defect_density)
        good = gross * y
        cost = args.wafer_cost / good if good else float("inf")
        accels = good / args.dies_per_package
        print(f"{name:<8}{y:>8.1%}{good:>11.1f}{cost:>12,.0f}{accels:>14.1f}")
    print("\nEstimates only: real yields also depend on redundancy, binning "
          "and packaging (e.g. CoWoS) losses, which are not modeled here.")


if __name__ == "__main__":
    main()
