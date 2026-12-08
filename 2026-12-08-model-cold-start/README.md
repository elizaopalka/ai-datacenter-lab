# Model Cold-Start Estimator

When traffic jumps, an inference service starts more copies (replicas) of a
model. Each copy must load its weights into GPU memory first, and the GPUs do
no useful work while they wait. This script estimates that delay.

## The idea

A load streams through several links, and the slowest one sets the pace:

    ready time = fixed startup + model size / slowest link

It compares three places the weights might start:

- **Shared storage:** simple, but every starting replica splits the same
  bandwidth, so a big scale-up can be slow.
- **Local NVMe:** already copied to each server, so loads do not compete.
- **Host RAM:** kept in server memory, limited only by the host-to-GPU link.

## Run it

```bash
python3 cold_start.py
python3 cold_start.py --params-b 400 --bytes-per-param 1 --replicas 2 32
```

Sample output with the defaults:

```
Model weights: 140 GB; fixed startup: 45 s

Seconds until ready, by where the weights start:
Replicas    Shared      NVMe  Host RAM  Shared-load bottleneck
       1        59        54        46  server network
       4        59        54        46  shared storage
      16       101        54        46  shared storage
      64       269        54        46  shared storage

Shared storage slows each load beyond about 4.0 simultaneous replicas.
```

## Assumptions

- Defaults are rough public estimates, not vendor specs. Replace them with
  measured speeds from your own system.
- One replica fills one server, and weights are split evenly across its GPUs.
- All replicas start together and share storage bandwidth equally.
- Links overlap perfectly (streaming). Loaders that finish one step before
  starting the next take longer.
