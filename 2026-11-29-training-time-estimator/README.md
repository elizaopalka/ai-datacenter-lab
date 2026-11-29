# Training time estimator

How long does it take to train a large language model, and how many GPU-hours
does it burn? A widely used rule of thumb says training a dense transformer
costs about **6 × parameters × tokens** floating-point operations (roughly 2 for
the forward pass and 4 for the backward pass, per parameter per token).

Divide that by what the cluster can actually sustain and you get wall-clock time:

```
time = (6 × N × D) / (GPUs × peak FLOPS × MFU)
```

**MFU** (model FLOPs utilization) is the fraction of peak hardware throughput
the training job really achieves. Large runs commonly report somewhere around
30–50%, because of communication, memory bandwidth limits and pipeline bubbles.

## Run it

```bash
python3 training_time.py
python3 training_time.py --params-b 8 --tokens-t 15 --gpus 1024
python3 training_time.py --params-b 405 --tokens-t 15 --gpus 16384 --mfu 0.38
```

Options:

| Flag | Meaning | Default |
|------|---------|---------|
| `--params-b` | Model size, billions of parameters | 70 |
| `--tokens-t` | Training tokens, trillions | 2 |
| `--gpus` | Number of accelerators | 2048 |
| `--peak-tflops` | Peak dense BF16 TFLOPS per accelerator | 1000 |
| `--mfu` | Model FLOPs utilization (0–1) | 0.40 |
| `--gpu-hour-cost` | Assumed price per GPU-hour, USD | 2.50 |

## Caveats

- All defaults are **rough public estimates**, not vendor specifications.
  Check your hardware's datasheet for its actual peak throughput and precision.
- The 6·N·D rule applies to dense models; mixture-of-experts models should use
  *active* parameters per token instead of total parameters.
- Real runs take longer: hardware failures, checkpoint restarts, evaluations
  and data pipeline stalls all add time that this estimate ignores.
