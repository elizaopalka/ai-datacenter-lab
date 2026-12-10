# GPU power capping under a fixed site power budget

Many AI data centers are limited by power, not floor space. One lever is
**power capping**: running each GPU below its maximum board power. Each GPU
gets a little slower, but because performance usually falls more slowly than
power, more GPUs fit inside the same megawatts and total throughput can go up.
The catch is capital cost: you buy more GPUs to get that extra throughput.

This script makes the trade-off visible. For each cap level it shows:

- watts per GPU (capped GPU power plus a fixed share for CPUs, NICs, fans, switches)
- how many GPUs fit in the site's IT power
- relative per-GPU speed, modeled as `cap ** alpha`
- relative fleet throughput and relative capex per unit of throughput

`alpha` is the key assumption. `alpha = 0` means capping costs no speed;
`alpha = 1` means speed drops in proportion to power. The default of 0.4 is an
illustrative guess; memory-bound inference tends to tolerate caps better than
compute-bound training. Measure it on your own workload if you can.

## Run

```bash
python3 power_capping.py
python3 power_capping.py --site-mw 20 --alpha 0.7 --caps 1,0.75,0.5
python3 power_capping.py --gpu-watts 700 --other-watts 300 --gpu-cost 30000
```

## Takeaways

- When the fixed "other" power per GPU is large, deep caps help less, because
  that overhead does not shrink with the cap.
- With a high `alpha`, capping can lower fleet throughput while still raising capex.
- Capping is also a quick way to fit a cluster into a power limit, or to shave
  peaks, without new electrical work.

All defaults (GPU power, per-GPU overhead, cost, alpha) are rough public
estimates for illustration, not vendor specifications.
