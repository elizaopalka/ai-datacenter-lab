# Optical interconnect power estimator

Large GPU clusters need a lot of network links, and most are optical. Each
optical link has a transceiver at both ends, drawing power around the clock.
In a three-tier network that is about six transceivers per GPU port.

This script compares four ways to build the links:

- **All DSP pluggables**: standard modules with a signal-processing chip.
- **Copper to GPU + DSP**: passive copper for the short first hop, optics above.
- **All linear pluggables**: modules that drop the DSP to save power.
- **DSP to GPU + co-packaged**: switch-to-switch optics built in next to the
  switch chip, with normal pluggables on the GPU links.

## Run it

```bash
python3 optics_power.py
python3 optics_power.py --gpus 100000 --tiers 3
python3 optics_power.py --gpus 1024 --tiers 2 --dsp-watts 12
```

## How it works

A non-blocking fat-tree has the same number of links at every layer, so:

    links = GPUs x ports per GPU x tiers
    link ends = 2 x links
    power = sum of link ends x watts per end

Yearly cost multiplies that by PUE, 8,760 hours and the electricity price.
Expected failures are modules x annual failure rate / 52.

## Caveats

Defaults are rough estimates for 800G-class links, not vendor specs. Switch
chips, NICs and spare modules are left out, and oversubscribed networks need
fewer links. Copper only reaches a few meters, so it may not suit every
layout. Co-packaged failures are not modeled; the lower count for that design
only reflects having fewer pluggable modules.
