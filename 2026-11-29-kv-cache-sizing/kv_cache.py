#!/usr/bin/env python3
"""Estimate the KV cache memory a transformer needs during inference.

KV cache bytes = 2 (K and V) * layers * kv_heads * head_dim
                 * context_tokens * batch * bytes_per_value
"""
import argparse

BYTES = {"fp32": 4, "fp16": 2, "bf16": 2, "fp8": 1, "int8": 1, "int4": 0.5}


def kv_cache_bytes(layers, kv_heads, head_dim, context, batch, dtype):
    return 2 * layers * kv_heads * head_dim * context * batch * BYTES[dtype]


def main():
    p = argparse.ArgumentParser(description="KV cache memory estimator")
    # Defaults roughly resemble a public ~70B model with grouped-query attention.
    p.add_argument("--layers", type=int, default=80)
    p.add_argument("--kv-heads", type=int, default=8,
                   help="key/value heads (fewer than query heads with GQA)")
    p.add_argument("--head-dim", type=int, default=128)
    p.add_argument("--context", type=int, default=8192, help="tokens per sequence")
    p.add_argument("--batch", type=int, default=16, help="concurrent sequences")
    p.add_argument("--dtype", choices=BYTES, default="fp16")
    p.add_argument("--gpu-mem-gb", type=float, default=80.0,
                   help="memory per GPU, for a rough GPU count")
    p.add_argument("--weights-gb", type=float, default=140.0,
                   help="model weight memory (e.g. 70B params * 2 bytes)")
    a = p.parse_args()

    per_token = kv_cache_bytes(a.layers, a.kv_heads, a.head_dim, 1, 1, a.dtype)
    total = kv_cache_bytes(a.layers, a.kv_heads, a.head_dim,
                           a.context, a.batch, a.dtype)
    gb = total / 1e9
    combined = gb + a.weights_gb
    gpus = -(-combined // (a.gpu_mem_gb * 0.9))  # leave ~10% headroom

    print(f"KV cache per token:      {per_token / 1024:.1f} KiB")
    print(f"KV cache per sequence:   {per_token * a.context / 1e9:.2f} GB")
    print(f"KV cache total (batch):  {gb:.1f} GB")
    print(f"Weights + KV cache:      {combined:.1f} GB")
    print(f"GPUs needed (~{a.gpu_mem_gb:.0f} GB, 90% usable): {int(gpus)}")

    print("\nContext length vs total KV cache at this batch size:")
    for ctx in (2048, 8192, 32768, 131072):
        t = kv_cache_bytes(a.layers, a.kv_heads, a.head_dim, ctx, a.batch, a.dtype)
        print(f"  {ctx:>7} tokens: {t / 1e9:8.1f} GB")


if __name__ == "__main__":
    main()
