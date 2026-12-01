# Tokens-per-dollar inference cost estimator

When a GPU serves a language model, its cost is mostly the hourly price of the
GPU (hardware, hosting, power, all rolled together). Divide that by how many
tokens it actually produces in an hour and you get the cost per token.

The big lever is **utilization**: a GPU sitting idle still costs money, so a
server that is busy 30% of the time makes tokens about twice as expensive as
one busy 60% of the time. The script also splits out the electricity share,
which is usually a small slice of the total compared with the GPU itself.

## How it works

- Effective tokens/hour = tokens per second at full load x 3600 x utilization
- Cost per 1M tokens = GPU-hour cost / effective tokens per hour x 1,000,000
- Energy per 1M tokens = GPU kW x PUE / effective tokens per hour x 1,000,000

## Run it

```bash
python3 tokens_per_dollar.py
python3 tokens_per_dollar.py --gpu-hour-cost 4 --tokens-per-sec 3000 --utilization 0.5
python3 tokens_per_dollar.py --price-per-m 1.00   # show gross margin at a selling price
```

Options: `--gpu-hour-cost`, `--tokens-per-sec`, `--utilization`, `--gpu-kw`,
`--pue`, `--kwh-price`, `--price-per-m`. Run with `--help` for details.

## Caveats

Defaults are rough public estimates, not vendor specs. Real throughput varies
by an order of magnitude or more with model size, batch size, prompt/output
length, quantization and serving software. Input (prompt) tokens are much
cheaper to process than output tokens and are not modeled separately here.
