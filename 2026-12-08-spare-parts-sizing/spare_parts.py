"""Estimate how many spare parts a GPU cluster should keep on site."""
import argparse
import math


def poisson_cdf(k, mean):
    """Probability of k or fewer failures when `mean` are expected."""
    if mean == 0:
        return 1.0
    return min(1.0, math.fsum(
        math.exp(i * math.log(mean) - mean - math.lgamma(i + 1)) for i in range(k + 1)))


def spares_needed(mean, service_level):
    """Smallest stock that covers demand with at least `service_level` probability."""
    k = 0
    while poisson_cdf(k, mean) < service_level:
        k += 1
    return k


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--gpus", type=int, default=4096)
    p.add_argument("--gpus-per-server", type=int, default=8)
    p.add_argument("--optics-per-gpu", type=float, default=4, help="optical transceivers per GPU")
    p.add_argument("--psus-per-server", type=int, default=6)
    p.add_argument("--gpu-afr", type=float, default=5, help="GPU annual failure rate, %%")
    p.add_argument("--optic-afr", type=float, default=2, help="transceiver annual failure rate, %%")
    p.add_argument("--psu-afr", type=float, default=1.5, help="power supply annual failure rate, %%")
    p.add_argument("--lead-days", type=float, default=30, help="days to get a replacement")
    p.add_argument("--service-level", type=float, default=99,
                   help="chance of not running out during the lead time, %%")
    a = p.parse_args()
    if a.gpus < 1 or a.gpus_per_server < 1:
        p.error("--gpus and --gpus-per-server must be at least 1")
    if min(a.optics_per_gpu, a.psus_per_server, a.gpu_afr, a.optic_afr, a.psu_afr, a.lead_days) < 0:
        p.error("counts, failure rates and lead time cannot be negative")
    if not 0 < a.service_level <= 99.99:
        p.error("--service-level must be above 0 and at most 99.99")

    servers = math.ceil(a.gpus / a.gpus_per_server)
    parts = [("GPUs", a.gpus, a.gpu_afr),
             ("Optics", round(a.gpus * a.optics_per_gpu), a.optic_afr),
             ("Power supplies", servers * a.psus_per_server, a.psu_afr)]
    level = a.service_level / 100

    print(f"{a.gpus:,} GPUs in {servers:,} servers, {a.lead_days:g}-day lead time, "
          f"{a.service_level:g}% service level\n")
    print(f"{'Part':<16}{'Installed':>10}{'Fail/year':>11}{'Expected':>10}{'Spares':>8}{'Buffer':>8}")
    for name, count, afr in parts:
        yearly = count * afr / 100
        mean = yearly * a.lead_days / 365
        stock = spares_needed(mean, level)
        print(f"{name:<16}{count:>10,}{yearly:>11.1f}{mean:>10.1f}{stock:>8,}{stock - mean:>8.1f}")

    print("\nGPU spares by lead time")
    for days in (7, 14, 30, 60, 90):
        mean = a.gpus * a.gpu_afr / 100 * days / 365
        print(f"  {days:>3} days: {spares_needed(mean, level):>5,} spares ({mean:.1f} failures expected)")


if __name__ == "__main__":
    main()
