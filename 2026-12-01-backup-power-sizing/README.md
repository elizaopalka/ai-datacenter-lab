# UPS battery and backup generator sizing

When grid power drops, an AI data hall cannot just pause: GPUs mid-training
lose work and cooling stops. Two layers keep it running:

1. **UPS batteries** bridge the first few minutes, carrying the IT load while
   generators start and sync.
2. **Diesel (or gas) generators** then carry the whole facility, including
   cooling, for as long as there is fuel on site.

This script estimates both:

- battery energy delivered = IT load x ride-through time
- battery nameplate = delivered / inverter efficiency / depth of discharge x aging factor
- facility load = IT load x PUE, then the number of generators needed, plus N+x redundancy
- fuel for a chosen number of hours at full load

## Run it

```bash
python3 backup_power.py
python3 backup_power.py --it-load-kw 20000 --runtime-min 10 --redundant 2
python3 backup_power.py --help
```

## Notes

All defaults (95% UPS efficiency, 80% depth of discharge, 1.25 aging factor,
2.5 MW generator units, ~0.27 L of diesel per kWh) are rough public estimates,
not vendor specs. Real designs depend on equipment choices, battery chemistry,
local codes, and how much of the cooling plant is on UPS. Fuel use at partial
load is lower per hour but less efficient per kWh.
