# Spare parts sizing estimator

In a big cluster something is always broken. If replacements take weeks to
arrive, the site needs spares on the shelf. How many?

Stocking only the *expected* number of failures is not enough: in roughly half
of lead-time windows you would run out. This script treats failures as random
and independent (a Poisson process) and finds the smallest stock that covers
the lead time with a chosen probability, called the service level.

- `expected failures = parts x annual failure rate x lead days / 365`
- `spares = smallest stock where P(failures <= stock) >= service level`

It assumes each part used is reordered right away. Large fleets need
proportionally smaller buffers, because random ups and downs average out.

## Run it

```bash
python3 spare_parts.py
python3 spare_parts.py --gpus 512 --lead-days 60
python3 spare_parts.py --gpu-afr 9 --service-level 99.9
```

`Expected` is the average number of failures during the lead time. `Buffer` is
the extra stock held on top of that.

## Notes

Defaults are rough estimates, not vendor figures. Real failure rates vary
widely with hardware, age, workload and temperature, so use your own repair
logs if you have them. Failures that cluster together (a bad batch, a cooling
incident, early-life faults) break the independence assumption and call for
more spares.
