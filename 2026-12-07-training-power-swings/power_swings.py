#!/usr/bin/env python3
"""Estimate training power swings and what it takes to smooth them."""
import argparse


def positive(text):
    value = float(text)
    if value <= 0:
        raise argparse.ArgumentTypeError("must be greater than 0")
    return value


def fraction(text):
    value = float(text)
    if not 0 < value <= 1:
        raise argparse.ArgumentTypeError("must be above 0 and at most 1")
    return value


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--gpus", type=positive, default=20000)
    p.add_argument("--high-watts", type=positive, default=1200,
                   help="power per GPU while computing, with server share")
    p.add_argument("--low-watts", type=positive, default=600,
                   help="power per GPU while waiting on the network")
    p.add_argument("--compute-s", type=positive, default=1.5,
                   help="seconds at high power per step")
    p.add_argument("--wait-s", type=positive, default=0.5,
                   help="seconds at low power per step")
    p.add_argument("--target-swing", type=fraction, default=0.2,
                   help="share of the original swing allowed to remain")
    p.add_argument("--round-trip", type=fraction, default=0.9,
                   help="energy storage round-trip efficiency")
    a = p.parse_args()
    if a.low_watts >= a.high_watts:
        p.error("--low-watts must be below --high-watts")

    high = a.gpus * a.high_watts / 1e6  # MW
    low = a.gpus * a.low_watts / 1e6
    swing = high - low
    period = a.compute_s + a.wait_s
    avg = (high * a.compute_s + low * a.wait_s) / period
    cut = 1 - a.target_swing

    # Storage discharges during compute and recharges while GPUs wait.
    buffer_mj = cut * (high - avg) * a.compute_s
    storage_mw = cut * max(high - avg, avg - low)
    storage_loss = buffer_mj * (1 / a.round_trip - 1) / period

    # Alternative: run filler work so power never drops below a floor.
    floor = high - a.target_swing * swing
    filler_loss = (floor - low) * a.wait_s / period

    print(f"Load swings {low:.1f} to {high:.1f} MW (average {avg:.1f} MW)")
    print(f"Swing: {swing:.1f} MW every {period:.2f} s ({1 / period:.2f} Hz)")
    print(f"Target: at most {a.target_swing * swing:.1f} MW of swing\n")
    print("Option 1: energy storage")
    print(f"  power rating      {storage_mw:8.2f} MW")
    print(f"  usable energy     {buffer_mj:8.2f} MJ ({buffer_mj / 3.6:.2f} kWh)")
    print(f"  energy per GPU    {buffer_mj * 1e6 / a.gpus:8.0f} J")
    print(f"  average loss      {storage_loss:8.2f} MW ({storage_loss / avg:.1%})")
    print("Option 2: filler work (power floor)")
    print(f"  floor             {floor:8.2f} MW")
    print(f"  average loss      {filler_loss:8.2f} MW ({filler_loss / avg:.1%})")
    print(f"\nStorage cycles per day: {86400 / period:,.0f}")


if __name__ == "__main__":
    main()
