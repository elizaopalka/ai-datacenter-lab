# PUE and WUE energy/water estimator

Data centers are often judged by two efficiency ratios:

- **PUE (power usage effectiveness)** = total facility energy / IT energy.
  A PUE of 1.3 means that for every 1 kWh the servers use, another 0.3 kWh
  goes to cooling, power conversion losses, lighting and so on. 1.0 is the
  theoretical ideal.
- **WUE (water usage effectiveness)** = liters of water used on site per kWh
  of IT energy. Evaporative cooling towers use a lot of water; closed-loop
  liquid or dry cooling can use very little.

Water is also used *off site* to generate the electricity (for example in
thermal power plant cooling), so the script optionally adds a grid water
intensity on top of on-site use.

This script takes an average IT load and turns those ratios into annual
energy, electricity cost, and water numbers, plus a quick what-if table for
other PUE values.

## Run it

```bash
python3 pue_water.py
python3 pue_water.py --it-mw 10 --pue 1.15 --wue 0.2 --grid-water 2
python3 pue_water.py --help
```

Options: `--it-mw` (average IT load), `--pue`, `--wue` (L per IT kWh),
`--grid-water` (L per facility kWh, default 0), `--price` ($/kWh).

## Notes

Defaults (50 MW, PUE 1.3, WUE 1.8 L/kWh, $0.08/kWh) are rough public
estimates meant for illustration only. Real values vary widely with climate,
cooling design, season, utilization and the local power mix. The script
assumes a constant average load across the year. Standard library only.
