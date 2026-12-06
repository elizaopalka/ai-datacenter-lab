# Grid interconnection and substation sizing estimator

Before a large AI data center can open, the local utility has to agree to
deliver its power, usually through a new high-voltage substation. The
developer files an interconnection request for a peak demand in MW, and the
substation needs enough large transformers to step transmission voltage down,
with spares so a single failure does not take the site offline.

This script turns an IT load into a rough interconnection request and a
transformer count.

## How it works

1. **Facility peak** = IT load x PUE (cooling, power losses, lighting).
2. **Request** adds headroom for future growth.
3. **Apparent power (MVA)** = MW / power factor. Transformers are rated in
   MVA, not MW.
4. **Transformers** = request MVA / (nameplate MVA x max planned loading),
   rounded up, plus spares (N+1 by default).
5. **Line current** uses the three-phase formula `I = S / (sqrt(3) x V)`.
6. **Annual energy** = facility peak x load factor x 8,760 hours, with a
   rough comparison to average US household use (~10,500 kWh per year).

## Run it

```bash
python3 substation_sizing.py
```

Try a 1 GW campus on 345 kV lines with larger transformers and N+2:

```bash
python3 substation_sizing.py --it-mw 1000 --kv 345 --xfmr-mva 200 --redundancy 2
```

Run `python3 substation_sizing.py --help` for all options.

## Caveats

All defaults (PUE, power factor, transformer size, loading limits, household
use) are rough public estimates for illustration, not engineering values.
Real substation design depends on the utility's standards, the bus
configuration, short-circuit studies and local grid capacity, and real
interconnection timelines are often set by grid upgrades rather than the
substation itself.
