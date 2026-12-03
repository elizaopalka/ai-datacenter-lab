# Rack power density planner

AI servers pack a lot of power into a small box. An 8-GPU training server can
draw roughly 10 kW, while many older data center racks were built for well under
15 kW each. That means the number of servers you can put in a rack is often
limited by **power and cooling**, not by physical space.

This script estimates, for a given cluster:

- how many servers fit in one rack (by power budget and by rack units)
- whether power or space is the limit
- how many racks you need and how full each one is
- total IT load and the floor area the racks take up

It also prints a quick comparison across rack budgets (15 kW up to 130 kW) so
you can see why high-density, liquid-cooled racks shrink the footprint.

## Run it

```bash
python3 rack_density.py
python3 rack_density.py --servers 256 --rack-kw 60
python3 rack_density.py --server-u 4 --rack-kw 130 --m2-per-rack 3
```

Options: `--servers`, `--server-kw`, `--rack-kw`, `--server-u`, `--rack-u`,
`--overhead-kw` (switches, PDUs, fans per rack), `--m2-per-rack` (floor area
per rack including its share of the aisles). Run with `--help` for details.

## Notes

All defaults are rough public estimates, not vendor specifications. Real server
draw depends on the hardware and workload, and real rack layouts depend on the
facility's cooling, power distribution and aisle design. Treat the output as a
first-pass sizing sketch.
