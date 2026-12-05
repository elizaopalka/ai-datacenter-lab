# Data center site selection scorer

Choosing where to build an AI data center is a trade-off. Cheap power might
come with a dirty grid, a cool climate might be far from users, and a great
site might wait years for a grid connection. This script turns those
trade-offs into one comparable score.

## How it works

Each candidate site gets six numbers:

| Factor | Better when | Unit |
|--------|-------------|------|
| `power_price` | lower | $/MWh |
| `grid_carbon` | lower | gCO2/kWh |
| `free_cooling` | higher | hours/year cool enough for economizer cooling |
| `water_stress` | lower | 0 (low) to 5 (high) |
| `interconnect_years` | lower | years waiting for a grid connection |
| `latency_ms` | lower | round-trip ms to main users |

For each factor, the sites are scaled from 0 (worst in the list) to 1 (best in
the list). Those values are multiplied by weights and added up into a 0-100
score. Because of this, scores only mean something *relative to the other
sites you entered*.

## Run it

```bash
python3 site_score.py
```

Compare your own sites (repeat `--site`, values in the order of the table):

```bash
python3 site_score.py --site "A,50,100,4000,1,2,20" --site "B,60,50,3000,3,1,10"
```

Change priorities, e.g. for latency-sensitive inference:

```bash
python3 site_score.py --w-latency-ms 0.5
```

Run `python3 site_score.py --help` for all weight options.

## Notes

- The four default sites are invented examples with rough, illustrative
  numbers, not real locations.
- Default weights are a judgment call (power price and grid connection time
  weighted highest, since they often dominate AI campus planning). Adjust them
  to match your priorities.
- Real site selection also weighs land, tax incentives, fiber routes, permits,
  and natural hazard risk. Treat this as a first-pass screening tool.
