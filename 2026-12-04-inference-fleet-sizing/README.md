# Inference fleet sizing estimator

Training a model is a one-time burst of compute. Serving it is a cost that
never stops. This script estimates how many GPUs an inference service needs
for a given daily token volume, how much power that fleet draws, and how many
days of serving it takes to use as much compute as training the model did.

## How it works

- Each token processed costs about `2 x parameters` FLOPs.
- A GPU delivers its peak FLOPs times a utilization factor. Serving
  utilization is usually low because token-by-token generation is often
  limited by memory bandwidth rather than raw compute.
- The fleet is sized for **peak** traffic plus headroom for failures and
  maintenance, so it sits partly idle on average.
- Training compute uses the common `6 x parameters x training tokens` rule.

## Run it

```bash
python3 inference_fleet.py
python3 inference_fleet.py --params-b 8 --daily-tokens-b 500 --utilization 0.3
python3 inference_fleet.py --help
```

## Example output (defaults)

```
GPUs needed:           778
Average fleet busy:    42%
Fleet power:           0.78 MW
Days of serving to match training compute: 900
```

## Caveats

All defaults (GPU TFLOPS, utilization, kW per GPU, traffic shape) are rough
public estimates, not vendor specs. Real throughput depends heavily on batch
size, context length, quantization, KV cache size and the serving software.
Treat results as order-of-magnitude planning numbers.
