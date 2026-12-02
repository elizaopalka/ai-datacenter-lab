# Training run carbon footprint estimator

How much CO2 does training an AI model emit? It mostly comes down to two
numbers: how much electricity the run uses, and how "dirty" the grid supplying
it is. The same run can differ by more than 10x depending on where it happens.

This script estimates:

1. **Facility energy** = GPUs x GPU power x average utilization x server
   overhead (CPUs, memory, networking, storage) x PUE x hours
2. **Emissions** = energy x (1 - carbon-free share) x grid carbon intensity

It then shows the same run on a few example grids, from hydro/nuclear-heavy
to coal-heavy, so you can see how much siting matters.

## Run it

```bash
python3 carbon_estimator.py
python3 carbon_estimator.py --gpus 4096 --days 60 --grid 450
python3 carbon_estimator.py --grid 380 --clean-share 0.6   # partly matched by clean energy
```

Options: `--gpus`, `--gpu-watts`, `--util`, `--overhead`, `--pue`, `--days`,
`--grid` (gCO2e/kWh), `--clean-share` (0-1). Run with `-h` for details.

## Notes and caveats

- **All defaults are rough public estimates**, not vendor specs or measured
  values. The ~700 W GPU figure is in the range of current high-end training
  accelerators; real average draw depends heavily on the workload.
- Grid intensities are illustrative. Real values vary by region, season and
  hour of day; use your local grid operator's data for anything serious.
- `--clean-share` models contracts or on-site supply matched to the run
  (a "market-based" view). Hourly matching and annual matching are not the
  same thing, and this script does not distinguish them.
- Only operational emissions are counted. Embodied carbon from manufacturing
  GPUs, servers and the building is excluded and can be significant.
- The car comparison uses a rough ~4.6 t CO2 per car per year.

Standard library only; Python 3.8+.
