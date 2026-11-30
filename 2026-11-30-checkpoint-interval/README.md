# Checkpoint interval and failure overhead estimator

Large training runs span thousands of GPUs, and every extra GPU, host, cable
and switch is another thing that can fail. Even if one GPU only interrupts a
job every few years, a cluster of 16,000 of them can see an interruption every
few hours.

Training jobs survive this by saving **checkpoints** (the model and optimizer
state) at regular intervals. That creates a trade-off:

- checkpoint too often and you waste time writing checkpoints
- checkpoint too rarely and every failure throws away more work

This script estimates the cluster's mean time between failures (MTBF), the
expected number of failures over a run, and the checkpoint interval that
minimizes total lost time, using the classic Young/Daly approximation:

```
optimal interval ≈ sqrt(2 × checkpoint_time × cluster_MTBF)
cluster_MTBF     = per_GPU_MTBF / number_of_GPUs
```

It also prints the overhead (share of wall-clock time lost to checkpointing,
recomputation and restarts) for a few common intervals.

## Run it

```bash
python3 checkpoint_interval.py
python3 checkpoint_interval.py --gpus 1024 --interval-minutes 60
python3 checkpoint_interval.py --checkpoint-minutes 0.5 --restart-minutes 5
```

Options: `--gpus`, `--gpu-mtbf-hours`, `--checkpoint-minutes`,
`--restart-minutes`, `--interval-minutes`, `--job-days`.

## Notes

- Defaults are rough public estimates, not vendor specs. The default per-GPU
  MTBF (50,000 hours) is chosen to give roughly one interruption every few
  hours at ~16k GPUs, which is in the range large labs have publicly reported.
  It lumps in host, network and software failures, not just the GPU.
- The model assumes failures are random and independent and that the interval
  is much shorter than the MTBF. Correlated failures (a whole rack losing power)
  break that assumption.
- Faster restarts and asynchronous checkpointing (writing to host memory first,
  then storage in the background) cut overhead far more than tuning the
  interval does. Try `--checkpoint-minutes 0.2 --restart-minutes 3`.
