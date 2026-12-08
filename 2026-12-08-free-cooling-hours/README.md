# Free-cooling hours estimator

When it is cold enough outside, a data center can reject its heat with fans
and pumps alone and leave the chillers off. This is called free cooling.
Liquid-cooled GPUs can often run on warmer water than air-cooled rooms need,
and warmer water can be cooled by outdoor air on more days of the year.

This script shows how many hours of free cooling you gain, and how much
chiller electricity you save, as the water temperature goes up.

## Run it

```
python3 free_cooling.py
python3 free_cooling.py --mean 24 --seasonal 10        # a hot climate
python3 free_cooling.py --supply 20 30 45 --heat-mw 100
```

## How it works

1. Outdoor temperature for each hour of the year is a yearly wave plus a daily wave.
2. A dry cooler can cool water to the outdoor temperature plus an "approach".
3. Each hour is then one of three cases:
   - **Free**: the dry cooler reaches the supply temperature by itself.
   - **Partial**: it removes some of the heat and the chiller does the rest.
   - **Chiller**: outdoor air is too warm to help.
4. Chiller energy = remaining heat / COP (heat moved per unit of electricity).

## Limits

Defaults are rough estimates for a temperate climate, not any specific site or
product. The smooth temperature curve has no heat waves or cold snaps, so
zero chiller hours here does not mean a site needs no chillers. Fan and pump
power, evaporative cooling and changes in COP with temperature are left out.
The maximum water temperature depends on the hardware, so check its documentation.
