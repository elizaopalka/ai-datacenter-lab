#!/usr/bin/env python3
"""Mixture-of-experts (MoE) memory vs compute estimator.

An MoE model stores every expert in GPU memory, but each token only runs
through a few of them. This script compares the memory a model needs
(total parameters) with the compute it uses per token (active parameters),
and contrasts it with a dense model of the same total size.
All defaults are rough, illustrative estimates, not specs of any real model.
"""
import argparse
import math


def main():
    p = argparse.ArgumentParser(description="Estimate MoE memory vs per-token compute.")
    p.add_argument("--shared-params-b", type=float, default=10.0,
                   help="parameters every token uses (attention, embeddings, router), billions")
    p.add_argument("--num-experts", type=int, default=64, help="experts per MoE layer")
    p.add_argument("--expert-params-b", type=float, default=1.5,
                   help="parameters of one expert summed over all layers, billions")
    p.add_argument("--top-k", type=int, default=4, help="experts each token is routed to")
    p.add_argument("--bytes-per-param", type=float, default=1.0,
                   help="1 = FP8/INT8, 2 = BF16, 0.5 = 4-bit")
    p.add_argument("--gpu-mem-gb", type=float, default=80.0, help="memory per GPU, GB")
    p.add_argument("--usable-frac", type=float, default=0.7,
                   help="fraction of GPU memory for weights (rest: KV cache, activations)")
    p.add_argument("--tokens-per-sec", type=float, default=50000.0,
                   help="target aggregate generation throughput, tokens/s")
    a = p.parse_args()

    if a.top_k > a.num_experts:
        p.error("--top-k cannot exceed --num-experts")

    total_b = a.shared_params_b + a.num_experts * a.expert_params_b
    active_b = a.shared_params_b + a.top_k * a.expert_params_b
    weights_gb = total_b * a.bytes_per_param  # 1e9 params * bytes / 1e9
    gpus_for_weights = math.ceil(weights_gb / (a.gpu_mem_gb * a.usable_frac))

    flops_per_token = 2 * active_b * 1e9          # ~2 FLOPs per active param
    dense_flops_per_token = 2 * total_b * 1e9
    pflops_needed = flops_per_token * a.tokens_per_sec / 1e15
    dense_pflops = dense_flops_per_token * a.tokens_per_sec / 1e15

    print("MoE memory vs compute (rough estimate)")
    print(f"  Total parameters:        {total_b:8.1f} B")
    print(f"  Active per token:        {active_b:8.1f} B  ({active_b / total_b:.0%} of total)")
    print(f"  Weight memory:           {weights_gb:8.1f} GB")
    print(f"  GPUs just to hold them:  {gpus_for_weights:8d}  "
          f"({a.gpu_mem_gb:.0f} GB each, {a.usable_frac:.0%} for weights)")
    print(f"  Compute per token:       {flops_per_token / 1e9:8.1f} GFLOPs")
    print(f"  Compute at {a.tokens_per_sec:,.0f} tok/s: {pflops_needed:6.2f} PFLOP/s useful work")
    print("Same-size dense model")
    print(f"  Compute per token:       {dense_flops_per_token / 1e9:8.1f} GFLOPs")
    print(f"  Compute at {a.tokens_per_sec:,.0f} tok/s: {dense_pflops:6.2f} PFLOP/s useful work")
    print(f"  MoE compute saving:      {total_b / active_b:8.1f}x fewer FLOPs per token, same memory")


if __name__ == "__main__":
    main()
