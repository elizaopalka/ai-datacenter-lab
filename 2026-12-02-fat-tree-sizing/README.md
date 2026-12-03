# Fat-tree network sizing calculator

Large AI training clusters connect thousands of GPUs with a "fat tree" (also
called a Clos or leaf-spine) network. GPUs plug into leaf switches, leaves
connect up to spine switches, and very large clusters add a third tier. In a
non-blocking design each switch uses half its ports facing down and half facing
up, so any GPU can talk to any other at full speed.

The switch port count (radix) sets how big the network can get:

- 2 tiers: up to k^2 / 2 endpoints (2,048 with 64-port switches)
- 3 tiers: up to k^3 / 4 endpoints (65,536 with 64-port switches)

Crossing a tier boundary roughly doubles the number of switches and optics per
GPU, which is why switch radix matters so much for cluster cost and power.

This script estimates:

- how many tiers a cluster needs
- switch counts per tier and in total
- host links, switch-to-switch links, and optical transceivers

## Run it

```bash
python3 fat_tree.py
python3 fat_tree.py --gpus 32768 --radix 64 --host-optics
python3 fat_tree.py --gpus 2048 --radix 128
python3 fat_tree.py --help
```

## Notes

- Defaults are rough illustrative values, not the design of any real cluster.
- It models a textbook non-blocking fat tree with identical switches. Real
  clusters often use rail-optimized layouts, oversubscription, or multi-plane
  designs that change the counts.
- Optics are an estimate: 2 transceivers per optical link. Short GPU-to-leaf
  links often use copper, so those are only counted with `--host-optics`.
- Counts assume full-size pods; partially filled tiers are rounded up.
