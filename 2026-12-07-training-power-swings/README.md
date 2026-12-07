# Training power swing estimator

In synchronous training, every GPU computes at the same time and then waits on
the network at the same time. The whole cluster's power draw rises and falls
together, sometimes by many megawatts every second or two. Utilities dislike
this: it can disturb voltage and, at certain frequencies, excite grid
oscillations.

This script estimates the size of the swing and compares two ways to smooth it:

1. **Energy storage** (capacitors or batteries) that discharges during compute
   and recharges during the wait. It wastes only the round-trip loss.
2. **Filler work** that keeps GPUs busy so power never falls below a floor. It
   needs no extra hardware but burns energy for nothing.

## Run it

```bash
python3 power_swings.py
python3 power_swings.py --gpus 100000 --target-swing 0.1
python3 power_swings.py --compute-s 600 --wait-s 30   # checkpoint pause
```

The energy needed is small (kilowatt-hours), but the power rating is large and
the storage cycles tens of thousands of times a day. That is why capacitors
suit step-to-step swings better than ordinary batteries. Longer pauses, such as
checkpoints, need far more energy.

## Assumptions

Defaults are rough estimates, not vendor specs. The model is a simple square
wave with all GPUs perfectly in sync, which is a worst case. Cooling load is
left out.
