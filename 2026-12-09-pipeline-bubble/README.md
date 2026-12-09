# Pipeline-parallel bubble estimator

Large models are often split across GPUs by layer: GPU 1 runs the first
layers, GPU 2 the next, and so on. This is *pipeline parallelism*. At the
start and end of every training step, some stages sit idle waiting for work
to flow through the pipeline. That idle time is called the **bubble**.

For common schedules (GPipe, 1F1B), with `p` stages and `m` micro-batches
per step, the idle fraction is roughly:

    bubble = (p - 1) / (m + p - 1)

Interleaved schedules give each GPU `v` smaller chunks of the model, which
shrinks the bubble to about `(p - 1) / (v*m + p - 1)`, at the cost of more
communication.

The script prints the bubble fraction, idle GPU-hours and a rough dollar
cost for a training run, plus a table showing how more micro-batches help.

## Run

```bash
python3 pipeline_bubble.py
python3 pipeline_bubble.py --stages 16 --microbatches 64 --virtual 2
python3 pipeline_bubble.py --gpus 1024 --hours 240 --gpu-hour-cost 3
```

## Notes

- Defaults (8 stages, 32 micro-batches, 4,096 GPUs, $2.50/GPU-hour, 30 days)
  are rough illustrative estimates, not figures from any specific run.
- The formula ignores communication time, unequal stage sizes and memory
  limits; real efficiency will be lower.
- More micro-batches shrink the bubble but need a larger global batch or
  smaller micro-batches, which can hurt per-GPU efficiency.
