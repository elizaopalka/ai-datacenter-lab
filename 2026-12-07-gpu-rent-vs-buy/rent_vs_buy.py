"""Compare renting cloud GPUs with owning them, and find the break-even utilization."""
import argparse

HOURS = 8760


def annual_capital(capex, residual_frac, years, rate):
    """Level yearly payment that recovers capex, net of discounted resale value."""
    if rate == 0:
        return capex * (1 - residual_frac) / years
    growth = (1 + rate) ** years
    net = capex - capex * residual_frac / growth
    return net * rate * growth / (growth - 1)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--capex", type=float, default=40000,
                   help="$ per GPU, including its share of server and network")
    p.add_argument("--years", type=float, default=4, help="useful life in years")
    p.add_argument("--residual", type=float, default=0.15, help="resale value, fraction of capex")
    p.add_argument("--rate", type=float, default=0.10, help="yearly cost of capital")
    p.add_argument("--opex", type=float, default=0.04,
                   help="yearly maintenance and staff, fraction of capex")
    p.add_argument("--kw", type=float, default=1.3, help="IT kW per GPU at full load")
    p.add_argument("--idle", type=float, default=0.3, help="idle power, fraction of full load")
    p.add_argument("--pue", type=float, default=1.25)
    p.add_argument("--elec", type=float, default=0.08, help="electricity, $ per kWh")
    p.add_argument("--colo", type=float, default=130,
                   help="colocation space, $ per IT kW per month, excluding electricity")
    p.add_argument("--rent", type=float, default=3.0, help="cloud price, $ per GPU-hour")
    a = p.parse_args()
    if a.years <= 0 or a.rent <= 0 or a.rate < 0 or not 0 <= a.idle <= 1:
        p.error("years and rent must be positive, rate >= 0, idle between 0 and 1")

    capital = annual_capital(a.capex, a.residual, a.years, a.rate)
    opex = a.capex * a.opex
    colo = a.colo * a.kw * 12
    full_elec = a.kw * a.pue * a.elec * HOURS
    idle_elec = full_elec * a.idle
    fixed = capital + opex + colo + idle_elec
    variable = full_elec - idle_elec  # extra electricity at 100% utilization

    print("Yearly cost of owning one GPU (estimate)")
    for name, cost in [("Capital", capital), ("Maintenance/staff", opex), ("Colocation", colo),
                       ("Electricity (full load)", full_elec)]:
        print(f"  {name:<24} ${cost:>9,.0f}")
    print(f"\n{'Utilization':>11} {'Own $/used hr':>14} {'Rent $/hr':>10}  Cheaper")
    for pct in (20, 40, 60, 80, 100):
        own = (fixed + variable * pct / 100) / (HOURS * pct / 100)
        print(f"{pct:>10}% {own:>14.2f} {a.rent:>10.2f}  {'own' if own < a.rent else 'rent'}")

    margin = a.rent * HOURS - variable
    if margin <= 0 or fixed > margin:
        print("\nRenting is cheaper at every utilization level.")
    else:
        print(f"\nBreak-even utilization: {fixed / margin:.0%}")


if __name__ == "__main__":
    main()
