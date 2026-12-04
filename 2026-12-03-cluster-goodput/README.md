# GPU cluster goodput estimator

A GPU cluster is paid for every hour, but only part of that time becomes useful
model training. This script multiplies a chain of efficiency factors to show
where the time goes:

1. **Healthy** - some GPUs are always down for repair, drain or maintenance.
2. **Allocated** - the scheduler rarely keeps every healthy GPU busy (queue gaps,
   fragmentation, jobs that don't fit the free nodes).
3. **Not lost to restarts** - hardware failures force jobs to restart from the
   last checkpoint and redo work.
4. **MFU (model FLOPs utilization)** - even a running job uses only a fraction of
   the GPU's peak math throughput because of memory, communication and overhead.

The product is the cluster's "goodput". The script also turns it into an
effective cost per useful GPU-hour and per exaFLOP of useful compute.

## Run it

```bash
python3 goodput.py
python3 goodput.py --gpus 16384 --allocated 0.92 --mfu 0.45
python3 goodput.py --help
```

## Notes

All defaults (peak TFLOPS, cost per GPU-hour, health, allocation, restart loss,
MFU) are rough public-ballpark estimates for illustration, not vendor specs or
measurements. Plug in your own numbers. The factors are treated as independent,
which is a simplification.
