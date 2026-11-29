#!/usr/bin/env python3
"""Rough estimate of GPU memory needed to serve or train a model.

All defaults are rough public rules of thumb, not vendor specs.
"""
import argparse
import math

# Approximate bytes per parameter for model weights.
WEIGHT_BYTES = {"fp32": 4.0, "bf16": 2.0, "fp16": 2.0, "fp8": 1.0, "int8": 1.0, "int4": 0.5}

# Common estimate for mixed-precision training with Adam:
# bf16 weights (2) + bf16 grads (2) + fp32 master weights (4) + Adam m and v (4 + 4).
TRAIN_BYTES_PER_PARAM = 16.0


def main():
    p = argparse.ArgumentParser(description="Estimate GPU memory for a model.")
    p.add_argument("--params-b", type=float, default=70.0,
                   help="model size in billions of parameters (default 70)")
    p.add_argument("--mode", choices=["inference", "training"], default="inference")
    p.add_argument("--precision", choices=sorted(WEIGHT_BYTES), default="bf16",
                   help="weight precision for inference (default bf16)")
    p.add_argument("--overhead", type=float, default=0.20,
                   help="extra fraction for activations, buffers, fragmentation (default 0.20)")
    p.add_argument("--gpu-mem-gb", type=float, default=80.0,
                   help="usable memory per GPU in GB (default 80)")
    args = p.parse_args()

    params = args.params_b * 1e9
    if args.mode == "inference":
        bytes_per_param = WEIGHT_BYTES[args.precision]
        label = f"{args.precision} weights"
    else:
        bytes_per_param = TRAIN_BYTES_PER_PARAM
        label = "weights + grads + Adam states (mixed precision)"

    base_gb = params * bytes_per_param / 1e9
    total_gb = base_gb * (1 + args.overhead)
    gpus = max(1, math.ceil(total_gb / args.gpu_mem_gb))

    print(f"Model size:        {args.params_b:g}B parameters")
    print(f"Mode:              {args.mode} ({label})")
    print(f"Bytes per param:   {bytes_per_param:g}")
    print(f"Base memory:       {base_gb:,.1f} GB")
    print(f"With overhead:     {total_gb:,.1f} GB")
    print(f"GPUs needed:       {gpus} x {args.gpu_mem_gb:g} GB (minimum, memory only)")
    if args.mode == "inference":
        print("Note: KV cache for long contexts or many users adds more on top.")
    else:
        print("Note: activations grow with batch size and sequence length; "
              "sharding (e.g. ZeRO/FSDP) spreads this across GPUs.")


if __name__ == "__main__":
    main()
