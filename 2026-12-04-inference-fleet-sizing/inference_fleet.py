#!/usr/bin/env python3
"""Estimate how many GPUs an inference service needs, and compare
a year of serving compute with the compute used to train the model.

Rules of thumb (rough estimates):
  inference FLOPs per token ~= 2 * parameters
  training FLOPs            ~= 6 * parameters * training tokens
"""
import argparse
import math

SECONDS_PER_DAY = 86_400


def main():
    p = argparse.ArgumentParser(description="Inference fleet sizing estimator")
    p.add_argument("--params-b", type=float, default=70, help="model parameters, billions")
    p.add_argument("--daily-tokens-b", type=float, default=50,
                   help="tokens processed per day (prompt + output), billions")
    p.add_argument("--gpu-tflops", type=float, default=1000,
                   help="peak dense BF16 TFLOPS per GPU (rough H100-class estimate)")
    p.add_argument("--utilization", type=float, default=0.25,
                   help="fraction of peak FLOPs achieved in serving (decode is often memory-bound)")
    p.add_argument("--peak-ratio", type=float, default=2.0,
                   help="peak-hour traffic divided by average traffic")
    p.add_argument("--headroom", type=float, default=0.2,
                   help="extra capacity for failures and maintenance (0.2 = 20%%)")
    p.add_argument("--gpu-kw", type=float, default=1.0,
                   help="facility kW per GPU incl. server overhead (estimate)")
    p.add_argument("--train-tokens-t", type=float, default=15,
                   help="tokens used to train the model, trillions")
    a = p.parse_args()

    params = a.params_b * 1e9
    avg_tokens_s = a.daily_tokens_b * 1e9 / SECONDS_PER_DAY
    peak_tokens_s = avg_tokens_s * a.peak_ratio
    flops_per_token = 2 * params
    gpu_flops = a.gpu_tflops * 1e12 * a.utilization
    tokens_s_per_gpu = gpu_flops / flops_per_token

    gpus = math.ceil(peak_tokens_s / tokens_s_per_gpu * (1 + a.headroom))
    avg_busy = avg_tokens_s / (gpus * tokens_s_per_gpu)

    infer_year = flops_per_token * a.daily_tokens_b * 1e9 * 365
    train = 6 * params * a.train_tokens_t * 1e12

    print(f"Average load:          {avg_tokens_s:,.0f} tokens/s")
    print(f"Peak load:             {peak_tokens_s:,.0f} tokens/s")
    print(f"Throughput per GPU:    {tokens_s_per_gpu:,.0f} tokens/s (estimate)")
    print(f"GPUs needed:           {gpus:,}")
    print(f"Average fleet busy:    {avg_busy:.0%}")
    print(f"Fleet power:           {gpus * a.gpu_kw / 1000:,.2f} MW")
    print(f"Inference FLOPs/year:  {infer_year:.2e}")
    print(f"Training FLOPs:        {train:.2e}")
    print(f"Days of serving to match training compute: {train / (infer_year / 365):,.0f}")


if __name__ == "__main__":
    main()
