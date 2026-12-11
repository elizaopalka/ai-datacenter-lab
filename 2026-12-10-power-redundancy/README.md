# Power redundancy (N, N+1, N+2, 2N) availability estimator

AI data halls run on power modules such as UPS units and generators. Designers
add spare modules so the load survives when one breaks. The common schemes are:

- **N**: exactly enough modules to carry the load, no spare
- **N+1 / N+2**: one or two spare modules shared by the whole system
- **2N**: two complete, independent systems, each able to carry the full load

This script estimates how often each design would have too few modules running,
and what the extra modules cost, so you can see how fast the benefit of each
spare shrinks.

## How it works

- N = load / module size, rounded up
- Each module is up with the same probability (its availability), independently
- N+1 and N+2 are up when at least N of their modules are up (binomial sum)
- 2N is modelled as two separate paths of N modules; the load survives if
  either path has all of its modules up
- "Short hrs/yr" = (1 - availability) x 8,760 hours; "nines" = -log10(1 - availability)

## Run it

```bash
python3 redundancy.py
python3 redundancy.py --load-mw 50 --module-mw 3 --availability 0.995
python3 redundancy.py --module-cost-m 2.0
```

## Reading the results

With many modules, N+1 often beats 2N in this simple model, because a 2N path
fails if *any* one of its N modules fails. Real 2N designs are still popular
because they remove single points of failure in switchgear and distribution and
let a whole side be shut down for maintenance, which a module-count model does
not capture. Treat the output as a way to compare spare counts, not as a
predicted uptime figure.

## Notes

- Defaults (20 MW load, 2.5 MW modules, 99.9% module availability, $1.5M per
  module) are rough public-style estimates for illustration, not vendor data.
- Failures are assumed independent. Common-mode events (a utility outage, a
  bad firmware update, a fire) make every design worse than shown here.
- Standard library only; needs Python 3.8+.
