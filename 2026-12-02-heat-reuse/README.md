# Data center heat reuse estimator

Almost every watt a GPU uses ends up as heat. Most data centers throw that heat
away through cooling towers or dry coolers. Some sites in Northern Europe instead
pipe it into district heating networks that warm nearby homes.

The catch is temperature. Liquid-cooled racks return water at roughly 40C,
while many heating networks want 70C or more. A heat pump bridges that gap: it
uses some electricity to "lift" the heat, and that electricity also becomes heat.
The ratio of heat delivered to electricity used is the COP.

This script estimates:

- how much heat can be captured from a given IT load
- how much electricity the heat pump needs, and how much heat reaches the network
- how many homes that could heat over a year, given seasonal demand
- a rough net CO2 saving compared with gas boilers

## Run it

```bash
python3 heat_reuse.py
python3 heat_reuse.py --it-mw 50 --capture 0.8 --cop 4 --utilization 0.6
python3 heat_reuse.py --help
```

## Notes

- All defaults are rough public estimates, not figures from any real facility.
- Air-cooled halls capture far less useful heat than liquid-cooled ones, because
  exhaust air is cooler and harder to collect. Lower `--capture` for air cooling.
- `--utilization` matters most: heating demand is seasonal, so a lot of heat is
  still rejected in summer unless there is storage or an industrial user.
- The CO2 result depends heavily on the grid powering the heat pump.
