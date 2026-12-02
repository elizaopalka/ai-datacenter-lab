# Data center construction cost estimator

Before a single GPU arrives, an AI data center needs a building, a substation,
switchgear, UPS systems, backup generators and a cooling plant. Industry
discussions usually quote this "powered shell plus fit-out" cost per megawatt of
critical IT load, and public estimates commonly land somewhere around $8M to
$15M per MW, with liquid-cooled AI halls toward the higher end.

This script estimates:

- total facility capex for a given IT load, with an optional liquid cooling premium
- a rough split across electrical, mechanical, building and other costs
- the annualized cost of that capex over the facility's life (using a capital
  recovery factor, the same math as a mortgage payment)
- what that works out to per kW-month of IT capacity actually in use

The per kW-month figure is useful because colocation is often priced that way,
so you can see how much of a rental price is just paying back the building.

## Run it

```bash
python3 construction_cost.py
python3 construction_cost.py --it-mw 300 --cost-per-mw 13 --liquid-premium 0.15
python3 construction_cost.py --it-mw 20 --liquid-premium 0 --occupancy 0.7
python3 construction_cost.py --help
```

## Notes

- All defaults, including the category split, are rough public estimates, not
  figures from any real project or vendor.
- Electrical infrastructure is usually the largest share, which is why power
  availability drives so much of site selection.
- The result excludes IT equipment. GPU servers typically cost several times
  more than the building that houses them, and are replaced far more often.
- It also excludes electricity, staff, maintenance, taxes and grid upgrade fees,
  which vary a lot by location.
- Low `--occupancy` raises the cost per used kW quickly: an empty hall still has
  to be paid for.
