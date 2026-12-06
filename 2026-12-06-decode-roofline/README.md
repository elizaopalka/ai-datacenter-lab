# LLM decode throughput roofline estimator

When a language model generates text, it produces one token per step for
every request in the batch. Each step has to stream all of the model's
weights out of GPU memory, plus every request's KV cache (the stored
attention keys and values for its context). The actual math is small by
comparison, so decode is usually limited by **memory bandwidth**, not by
the chip's headline FLOPS.

This script uses a simple "roofline" model to estimate decode speed for one
accelerator at different batch sizes, and tells you which limit you hit.

## How it works

For a batch of `B` requests, one decode step:

- **reads** `params * bytes_per_param` of weights (shared by the batch)
  plus `B * context * kv_bytes_per_token` of KV cache
- **computes** about `2 * params * B` FLOPs

Step time is the slower of `bytes / bandwidth` and `FLOPs / peak_FLOPS`
(both scaled by an efficiency factor). Throughput is `B / step_time`.

The script also prints the weights-only crossover batch,
`peak_FLOPS * bytes_per_param / (2 * bandwidth)`. Below it, adding requests
is almost free because the weights are read anyway. In practice the KV cache
grows with batch and context, so long contexts stay memory-bound even at
large batches.

## Run it

```bash
python3 decode_roofline.py
```

Try a small BF16 model with long context:

```bash
python3 decode_roofline.py --params-b 8 --bytes-per-param 2 --kv-kb-per-token 128 --context 32768 --batches 1,16,64
```

Options: `--params-b`, `--bytes-per-param`, `--kv-kb-per-token`, `--context`,
`--hbm-tbps`, `--peak-tflops`, `--efficiency`, `--batches`.

## What it shows

- Per-request speed falls as batch grows, but total tokens/s rises: the
  core trade-off between latency and cost per token.
- Quantizing weights (fewer bytes per parameter) speeds decode almost
  linearly while memory-bound.
- Long contexts make the KV cache, not the weights, the dominant traffic.

## Caveats

Defaults are rough public estimates for a current high-end data center
accelerator and a ~70B grouped-query-attention model, not vendor specs.
The model ignores whether everything fits in memory, multi-GPU
communication, prefill, speculative decoding and kernel overheads beyond a
single efficiency factor. Treat outputs as order-of-magnitude guidance.
