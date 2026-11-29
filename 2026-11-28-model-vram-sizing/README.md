# Model VRAM sizing

How much GPU memory does a model actually need? A quick rule of thumb is
**parameters x bytes per parameter**, plus some headroom.

- **Inference:** weights only. A 70B model in bf16 (2 bytes per parameter) is
  about 140 GB before overhead, so it does not fit on a single 80 GB GPU.
  Quantizing to int4 (0.5 bytes) brings it to about 35 GB.
- **Training:** much more. Mixed-precision training with the Adam optimizer is
  commonly estimated at about 16 bytes per parameter (weights, gradients, fp32
  master copy, and two optimizer states), before activations.

This script turns those rules of thumb into a memory total and a minimum GPU
count.

## Run it

```bash
python3 vram_sizing.py                                  # 70B, bf16 inference, 80 GB GPUs
python3 vram_sizing.py --precision int4                 # quantized inference
python3 vram_sizing.py --params-b 8 --mode training     # train an 8B model
python3 vram_sizing.py --params-b 405 --gpu-mem-gb 141  # larger GPUs
```

Options: `--params-b`, `--mode` (inference/training), `--precision`,
`--overhead` (fraction, default 0.20), `--gpu-mem-gb`.

## Caveats

Defaults are rough public estimates, not vendor specs. The GPU count is a
memory-only lower bound: it ignores KV cache (for inference), activation memory
that depends on batch size and sequence length, and the throughput you need.
Real deployments usually use more GPUs than this minimum.
