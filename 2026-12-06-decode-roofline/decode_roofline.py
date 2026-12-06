#!/usr/bin/env python3
"""Roofline estimate of LLM decode throughput on one accelerator.

Each decode step reads every model weight (shared by the whole batch) plus each
request's KV cache, and does about 2 FLOPs per parameter per token. The step
takes whichever is slower: moving the bytes or doing the math.
All defaults are rough public estimates, not vendor specs.
"""
import argparse


def step(batch, a):
    weight_bytes = a.params_b * 1e9 * a.bytes_per_param
    kv_bytes = batch * a.context * a.kv_kb_per_token * 1024
    flops = 2 * a.params_b * 1e9 * batch
    mem_s = (weight_bytes + kv_bytes) / (a.hbm_tbps * 1e12 * a.efficiency)
    compute_s = flops / (a.peak_tflops * 1e12 * a.efficiency)
    bound = "memory" if mem_s >= compute_s else "compute"
    return max(mem_s, compute_s), bound, (weight_bytes + kv_bytes) / 1e9


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--params-b", type=float, default=70, help="model parameters, billions")
    p.add_argument("--bytes-per-param", type=float, default=1, help="1 = FP8/INT8, 2 = BF16")
    p.add_argument("--kv-kb-per-token", type=float, default=160,
                   help="KV cache per token in KB (~160 for a 70B GQA model at 8-bit)")
    p.add_argument("--context", type=int, default=4096, help="tokens of context per request")
    p.add_argument("--hbm-tbps", type=float, default=3.3, help="memory bandwidth, TB/s (rough)")
    p.add_argument("--peak-tflops", type=float, default=1000, help="usable dense TFLOPS (rough)")
    p.add_argument("--efficiency", type=float, default=0.6, help="fraction of peak actually achieved")
    p.add_argument("--batches", default="1,8,32,64,128,256", help="comma-separated batch sizes")
    a = p.parse_args()

    knee = a.peak_tflops * a.bytes_per_param / (2 * a.hbm_tbps)
    print(f"Model {a.params_b:g}B params @ {a.bytes_per_param:g} B/param, context {a.context}")
    print(f"Weights-only compute/memory crossover: batch ~{knee:.0f}\n")
    print(f"{'batch':>6} {'GB read':>8} {'step ms':>8} {'tok/s/req':>10} {'tok/s total':>12}  bound")
    for b in (int(x) for x in a.batches.split(",")):
        t, bound, gb = step(b, a)
        print(f"{b:>6} {gb:>8.1f} {t * 1e3:>8.2f} {1 / t:>10.1f} {b / t:>12.0f}  {bound}")
    print("\nNote: ignores whether weights + KV actually fit in memory; "
          "split across GPUs if they do not.")


if __name__ == "__main__":
    main()
