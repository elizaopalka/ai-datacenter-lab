# GPU rent vs buy break-even

Should you rent GPUs by the hour or buy them? It mostly comes down to how busy
they will be. Rented GPUs cost nothing when you turn them off. Owned GPUs cost
almost the same whether they are working or idle, because most of the bill is
the hardware itself. This script finds the utilization where the two are equal.

## Run it

```bash
python3 rent_vs_buy.py
python3 rent_vs_buy.py --rent 2.0               # cheaper cloud price
python3 rent_vs_buy.py --years 3 --residual 0   # hardware ages faster
```

## How it works

- **Capital:** purchase price, less discounted resale value, spread into level
  yearly payments at your cost of capital.
- **Fixed running costs:** maintenance, staff, colocation and idle electricity.
- **Variable cost:** the extra electricity used when the GPU is busy.
- **Break-even utilization** = fixed yearly cost / (rent for a full year - variable cost)

Below the break-even, rent. Above it, own.

## Limits

Defaults are rough public estimates, not quotes; GPU prices and rental rates
change quickly. The model assumes you can rent only the hours you use, and it
ignores taxes, storage, data transfer fees, deployment delays and hardware failures.
