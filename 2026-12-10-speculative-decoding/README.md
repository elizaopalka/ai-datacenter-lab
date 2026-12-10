# Speculative decoding speedup estimator

Large language models generate text one token at a time, and each step has to
stream the model's weights out of GPU memory. For a single user stream that
step is usually limited by memory bandwidth, not math, so the GPU has spare
compute sitting idle.

**Speculative decoding** uses that spare compute. A small, fast *draft* model
guesses the next few tokens, and the big *target* model checks all of them in
one forward pass. Every guess the target agrees with is a token you got almost
for free. The output is the same as running the target model alone.

How much it helps depends on three things:

- **alpha**: how often the target accepts a draft token (higher is better)
- **gamma**: how many tokens the draft proposes per step
- **cost ratio**: how long a draft pass takes compared with a target pass

The script uses the expected-speedup formula from Leviathan et al. (2023),
*Fast Inference from Transformers via Speculative Decoding*:

```
tokens per step = (1 - alpha^(gamma+1)) / (1 - alpha)
speedup         = tokens per step / (gamma * cost_ratio + 1)
```

It sweeps gamma, shows the speedup and tokens/s for each value, and picks the
best. It also prints the extra target compute per kept token, which is the
catch: at large batch sizes the GPU is no longer idle, and the wasted
verification work can cancel out the gain.

## Run it

```bash
python3 spec_decode.py
python3 spec_decode.py --alpha 0.8 --cost-ratio 0.02 --max-gamma 8
python3 spec_decode.py --alpha 0.5 --cost-ratio 0.3   # a weak, slow draft model
```

Options: `--alpha`, `--cost-ratio`, `--max-gamma`, `--base-tps`
(baseline tokens/s per stream). Standard library only.

## Caveats

- Defaults are rough public estimates, not measurements of any specific model
  or GPU. Real acceptance rates vary a lot by task, model pair and sampling
  settings.
- The formula assumes each draft token is accepted independently and that the
  target can verify gamma + 1 tokens in about the time of one normal step,
  which holds best when decoding is memory-bound (small batches).
