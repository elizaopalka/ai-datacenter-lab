# GPU Cluster Power Estimator

How much power does an AI training cluster actually pull from the grid?

This script starts from GPU count and wattage, adds the rest of the server
(CPUs, memory, networking), scales by average utilization, then multiplies by
the facility's **PUE** (Power Usage Effectiveness) to include cooling and
power-conversion losses. From there it estimates yearly energy, cost and
emissions.

```bash
python estimator.py --gpus 4096 --gpu-watts 1000 --pue 1.2
```

## Key idea: PUE

`PUE = total facility power / IT equipment power`

- 1.0 is perfect (every watt goes to computing)
- ~1.1–1.2 is typical for modern hyperscale AI sites with liquid cooling
- ~1.5+ is common in older, air-cooled enterprise data centers

Defaults are rough public figures, not vendor specs. Adjust them for your case.
