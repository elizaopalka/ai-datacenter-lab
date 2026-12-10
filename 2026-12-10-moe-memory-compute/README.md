# Mixture-of-experts memory vs compute estimator

A mixture-of-experts (MoE) model splits its feed-forward layers into many
"experts" and a small router sends each token to only a few of them. That
creates a split that matters a lot for data center planning:

- **Memory** scales with *total* parameters, because every expert has to sit
  in GPU memory, ready for whichever token picks it.
- **Compute** scales with *active* parameters, because each token only runs
  through the shared layers plus its top-k experts.

So an MoE model can need as many GPUs (for memory) as a large dense model while
doing only a fraction of the arithmetic per token. This script puts numbers
on that gap.

## How it works

- total params = shared params + experts x params per expert
- active params = shared params + top-k x params per expert
- weight memory = total params x bytes per parameter
- compute per token is about 2 FLOPs per active parameter (a common rule of thumb)

It then compares against a dense model with the same total parameter count.

## Run it

```bash
python3 moe_estimator.py
python3 moe_estimator.py --bytes-per-param 2 --top-k 2
python3 moe_estimator.py --num-experts 128 --expert-params-b 0.8 --gpu-mem-gb 141
```

Run `python3 moe_estimator.py -h` for all options. Standard library only.

## Caveats

The defaults describe an illustrative model, not any real product, and are
rough public-style estimates. The script ignores KV cache, activations,
attention FLOPs that grow with context length, and all-to-all communication
between GPUs holding different experts, which in practice is often the main
cost of serving MoE models. Treat the output as a first-order estimate.
