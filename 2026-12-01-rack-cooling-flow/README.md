# Rack cooling flow: air vs liquid

AI racks are getting dense. A rack that once drew 10 kW can now draw 40 to
100+ kW, and every watt becomes heat that has to be carried away. This script
shows why air cooling runs out of room at those densities and how much liquid
flow would do the same job.

## The idea

Heat removed by a moving fluid follows a simple balance:

```
heat (W) = flow (kg/s) x specific heat (J/kg/K) x temperature rise (K)
```

Air is light and holds little heat, so you need huge volumes of it. Water
holds far more heat per litre, so a small pipe can replace a wall of fans.
The script reports, for each rack power:

- **All-air CFM**: airflow needed if air removes all the heat
- **Air OK?**: whether that fits under a rough per-rack airflow limit
- **Hybrid air CFM**: airflow still needed when direct liquid cooling captures
  part of the heat (the rest, such as memory, drives and power supplies, stays on air)
- **Liquid L/min**: coolant flow for the liquid-cooled share

## Run it

```bash
python3 cooling_flow.py
python3 cooling_flow.py --rack-kw 30 60 120 --air-dt 15 --liquid-share 0.75
python3 cooling_flow.py --help
```

## Notes

- Defaults are rough public estimates, not vendor specs: 12 C air rise,
  10 C liquid rise, 80% of heat on liquid, and ~3000 CFM as a loose practical
  airflow ceiling per rack.
- Fluid properties are approximate room-temperature values for air and water.
  Glycol mixes carry somewhat less heat than pure water.
- Real designs also depend on fan power, pressure drop, containment and rack
  layout. Treat the output as an order-of-magnitude estimate.
