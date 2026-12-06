# Rack busbar voltage comparison

AI racks have grown from around 10 kW to 100 kW and beyond. At that power,
the copper bar that feeds the rack becomes a real design problem, which is why
the industry is moving from roughly 54 V DC distribution toward 400 V and
800 V DC. This script shows why.

## How it works

- **Current:** `I = P / V`, so doubling the voltage halves the current.
- **Loss:** `I^2 * R`, with the current flowing out and back along the bar.

It compares each voltage in two ways:

1. **Sized at a fixed current density.** Each bar is just big enough for its
   current. Copper mass and loss both fall in proportion to `1 / V`.
2. **Same busbar for all.** Copper is held constant, so loss falls with
   `1 / V^2`.

## Run it

```bash
python3 busbar_voltage.py
```

Try a 1 MW rack:

```bash
python3 busbar_voltage.py --rack-kw 1000 --voltages 54,800
```

Options: `--rack-kw`, `--length-m`, `--density`, `--fixed-mm2`, `--temp-c`,
`--voltages`.

## Caveats

Defaults are rough public estimates, not vendor specs. The same-busbar column
is a thought experiment: at low voltages that bar may overheat well before
carrying the current shown. The model assumes constant load at nominal voltage
and covers only the busbar, not power supplies, connectors, the final
step-down to chip voltage, or insulation and arc-flash safety at high voltage.
