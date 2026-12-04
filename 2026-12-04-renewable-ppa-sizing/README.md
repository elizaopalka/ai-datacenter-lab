# Renewable PPA sizing estimator

Many AI data center operators sign power purchase agreements (PPAs) with
solar and wind farms so that, over a year, the clean energy they buy equals
the energy they use. Because solar and wind only produce a fraction of their
nameplate rating on average (their *capacity factor*), the farms need to be
much larger than the data center's load.

This script takes an IT load and PUE, splits annual energy between solar and
wind, and estimates:

- total annual energy use
- solar and wind nameplate capacity needed to match it
- rough land area for the solar portion
- annual PPA spend at a blended price

## Run it

```bash
python3 ppa_sizing.py
python3 ppa_sizing.py --it-mw 300 --pue 1.2 --solar-share 0.3 --wind-cf 0.40
python3 ppa_sizing.py --help
```

## Caveats

- Defaults (capacity factors, acres per MW, PPA price) are rough public
  estimates; real values vary a lot by region, technology and contract.
- This is *annual* matching. Matching every hour (24/7 carbon-free energy)
  requires batteries, firm clean power (hydro, geothermal, nuclear) or
  overbuilding, which this script does not model.
