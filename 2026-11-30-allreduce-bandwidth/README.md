# All-reduce network time estimator

In data-parallel training, every GPU computes gradients on its own slice of the
batch. Before the optimizer step, those gradients must be averaged across all
GPUs. That collective operation is called an **all-reduce**, and for large
models it moves a lot of data over the network on every step.

This script estimates how long one gradient all-reduce takes using the classic
**ring all-reduce** cost model:

```
bytes each GPU sends ≈ 2 × (N - 1) / N × gradient_size
time ≈ bytes_sent / (link_speed × efficiency) + 2 × (N - 1) × per_hop_latency
```

A useful property: the bandwidth term barely grows with the number of GPUs, so
the per-GPU link speed matters far more than cluster size. The script compares
the all-reduce time with your compute time per step for several link speeds
(100 / 200 / 400 / 800 Gb/s), so you can see when the network starts to become
the bottleneck.

## Run it

```bash
python3 allreduce_time.py
python3 allreduce_time.py --params-billion 70 --gpus 1024 --link-gbps 800
python3 allreduce_time.py --bytes-per-grad 4 --compute-seconds 1
```

Options: `--params-billion`, `--bytes-per-grad`, `--gpus`, `--link-gbps`,
`--efficiency`, `--latency-us`, `--compute-seconds`.

## Notes

- Defaults are rough public estimates, not vendor specs. 400 Gb/s per GPU is a
  common network class for current training clusters; the 80% efficiency and
  5 µs per-hop latency are illustrative round numbers.
- This is a simplified model of plain data parallelism with full gradients on a
  single flat ring. Real systems use faster links inside a server (e.g. NVLink),
  hierarchical or tree algorithms, gradient sharding (ZeRO/FSDP), tensor and
  pipeline parallelism, and overlap communication with the backward pass, all
  of which change the picture.
- "Step s (no overlap)" is the worst case. If communication is shorter than
  compute and fully overlapped, the step costs roughly the compute time alone.
