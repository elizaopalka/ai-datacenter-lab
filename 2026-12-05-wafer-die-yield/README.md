# Wafer die yield and cost estimator

Every AI accelerator starts as a die cut from a round silicon wafer. Big AI
chips are huge (close to the ~850 mm^2 lithography reticle limit), which
hurts in two ways: fewer of them fit on a wafer, and each one is more likely
to contain a defect. This is a big part of why AI chips are expensive and
supply is tight.

This script estimates how many usable dies one wafer produces and what each
good die costs in wafer terms.

## How it works

1. **Gross dies per wafer** uses the standard approximation
   `pi * r^2 / A - pi * d / sqrt(2 * A)`, where the second term accounts for
   partial dies lost at the round edge.
2. **Yield** (share of dies with no killer defect) is estimated two ways from
   die area `A` and defect density `D0`:
   - Poisson: `exp(-A * D0)` (pessimistic for large dies)
   - Murphy: `((1 - exp(-A * D0)) / (A * D0))^2`
3. **Cost per good die** = wafer cost / good dies.
4. **Accelerators per wafer** divides good dies by the number of compute dies
   in each finished package.

## Run it

```bash
python3 wafer_yield.py
```

Try a small inference chip or a dirtier, newer process node:

```bash
python3 wafer_yield.py --die-mm2 300 --dies-per-package 1
python3 wafer_yield.py --defect-density 0.2
```

Options: `--wafer-mm`, `--die-mm2`, `--defect-density`, `--wafer-cost`,
`--dies-per-package`.

## Caveats

Defaults are rough public estimates, not real foundry or vendor figures.
Real chips use redundancy and binning (selling partly defective dies with
some units disabled), so practical yields are higher than these models
suggest. Advanced packaging, HBM memory and testing add further cost and
losses that are not modeled here.
