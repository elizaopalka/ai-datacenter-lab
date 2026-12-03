# SMR power sizing estimator

Several large tech companies have announced deals to power data centers with
nuclear energy, including small modular reactors (SMRs). SMRs are smaller
reactors, often in the tens to a few hundred megawatts each, designed to be
built in factories and installed in groups.

Nuclear is attractive for AI because it runs around the clock with no carbon
emissions during operation, which matches the flat, always-on load of a
training cluster. But a reactor is not available 100% of the time: it stops
for refueling and maintenance. So a campus usually needs at least one spare.

This script estimates:

- the IT and total facility power of a GPU cluster
- how many reactor modules cover the peak load, plus spares
- yearly energy use versus yearly generation, and the surplus

## Run it

```bash
python3 smr_sizing.py
python3 smr_sizing.py --gpus 250000 --reactor-mwe 77 --spares 2
python3 smr_sizing.py --help
```

## Notes

- All defaults are rough public estimates, not specs for any real reactor
  design or facility. Published SMR designs range from roughly 50 to 300 MWe
  per module.
- `--watts-per-gpu` is the all-in server power divided by GPU count, not just
  the chip's rated power.
- A 90%+ capacity factor is typical for the existing US nuclear fleet; new SMR
  designs have little operating history, so treat that as an assumption.
- Real projects also need grid connection for backup and for selling surplus,
  plus long licensing and construction timelines that this script ignores.
