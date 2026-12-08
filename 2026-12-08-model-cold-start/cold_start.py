"""Estimate how long new inference replicas take to load a model and go live."""
import argparse


def positive(text):
    value = float(text)
    if value <= 0:
        raise argparse.ArgumentTypeError("must be greater than zero")
    return value


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--params-b", type=positive, default=70,
                   help="model parameters, in billions")
    p.add_argument("--bytes-per-param", type=positive, default=2,
                   help="2 for FP16, 1 for FP8, 0.5 for 4-bit")
    p.add_argument("--storage-gbs", type=positive, default=40,
                   help="total shared storage read speed, GB/s")
    p.add_argument("--nic-gbs", type=positive, default=10,
                   help="usable storage network speed per server, GB/s")
    p.add_argument("--nvme-gbs", type=positive, default=15,
                   help="local NVMe read speed per server, GB/s")
    p.add_argument("--gpus", type=positive, default=8,
                   help="GPUs per replica (one replica per server)")
    p.add_argument("--pcie-gbs", type=positive, default=25,
                   help="usable host-to-GPU speed per GPU, GB/s")
    p.add_argument("--init-s", type=float, default=45,
                   help="fixed startup: container, runtime, warm-up, seconds")
    p.add_argument("--replicas", type=int, nargs="+", default=[1, 4, 16, 64],
                   help="numbers of replicas starting at the same time")
    a = p.parse_args()
    if a.init_s < 0 or min(a.replicas) < 1:
        p.error("init-s cannot be negative and replicas must be at least 1")

    size_gb = a.params_b * a.bytes_per_param
    gpu_gbs = a.gpus * a.pcie_gbs
    local_s = a.init_s + size_gb / min(a.nvme_gbs, gpu_gbs)
    ram_s = a.init_s + size_gb / gpu_gbs

    print(f"Model weights: {size_gb:,.0f} GB; fixed startup: {a.init_s:.0f} s\n")
    print("Seconds until ready, by where the weights start:")
    print(f"{'Replicas':>8} {'Shared':>9} {'NVMe':>9} {'Host RAM':>9}"
          f"  Shared-load bottleneck")
    for n in a.replicas:
        paths = {"shared storage": a.storage_gbs / n,
                 "server network": a.nic_gbs,
                 "host-to-GPU link": gpu_gbs}
        slowest = min(paths, key=paths.get)
        shared_s = a.init_s + size_gb / paths[slowest]
        print(f"{n:>8} {shared_s:>9.0f} {local_s:>9.0f} {ram_s:>9.0f}  {slowest}")

    full = a.storage_gbs / a.nic_gbs
    print(f"\nShared storage slows each load beyond about {full:.1f} "
          "simultaneous replicas.")


if __name__ == "__main__":
    main()
