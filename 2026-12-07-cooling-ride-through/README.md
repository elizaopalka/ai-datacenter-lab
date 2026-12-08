# Cooling ride-through estimator

When power blips, batteries keep the GPUs running, but chillers often stop and
need several minutes to restart. Until then, all the heat goes into whatever
water and air is already in the building. This script estimates how long that
lasts before temperatures rise too far.

The idea is one formula, applied separately to the water loop and the hall air:

```
seconds = heat capacity (kJ per C) x allowed rise (C) / heat load (kW)
```

## Run it

```bash
python3 ride_through.py
python3 ride_through.py --loop-litres 60000          # add a buffer tank
python3 ride_through.py --liquid-share 0.95          # almost all liquid cooled
```

The table shows several GPU load levels, since throttling jobs during an outage
buys time. Air stores very little heat, so even a mostly liquid-cooled hall can
be limited by the small share of heat that still goes to air. The last line
sizes a buffer tank for the liquid side only; it does not fix the air side.

## Assumptions

Defaults are rough estimates for an imaginary 5 MW hall, not a real design.
The model assumes pumps and fans stay on backup power, water and air are each
well mixed, and no heat is removed until the chillers are fully back. It ignores
heat soaked up by racks, pipes and walls, which makes real air ride-through
longer, and hot spots, which can make it shorter.
