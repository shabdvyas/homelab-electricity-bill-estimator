"""Homelab Electricity Bill Estimator - slab tariff bill from appliance usage."""
from dataclasses import dataclass

@dataclass
class Appliance:
    name: str; watts: float; hours_per_day: float; days: int = 30
    @property
    def kwh(self): return self.watts * self.hours_per_day * self.days / 1000.0

SLABS = [(100, 3.0), (200, 5.0), (float("inf"), 7.5)]  # (units in slab, Rs/unit)

def slab_cost(units):
    cost, remaining, rows = 0.0, units, []
    for width, rate in SLABS:
        take = min(remaining, width)
        if take <= 0: break
        rows.append((take, rate, take*rate)); cost += take*rate; remaining -= take
    return cost, rows

def estimate(appliances, fixed=120.0, duty_pct=5.0):
    total_units = sum(a.kwh for a in appliances)
    energy, rows = slab_cost(total_units)
    duty = (energy + fixed) * duty_pct / 100.0
    return total_units, energy, fixed, duty, energy+fixed+duty, rows

def main():
    apps = [Appliance("AC 1.5T",1500,6),Appliance("Refrigerator",150,24),
            Appliance("Ceiling fans x3",225,14),Appliance("LED lights",120,8),
            Appliance("Washing machine",500,1),Appliance("TV",100,5),
            Appliance("Water pump",750,1)]
    units, energy, fixed, duty, total, rows = estimate(apps)
    print("=== Electricity Bill Estimator ===")
    for a in sorted(apps, key=lambda x:-x.kwh):
        print(f"{a.name:<20} {a.kwh:7.1f} kWh  ({a.kwh/units*100:4.1f}% of usage)")
    print(f"\nTotal consumption : {units:.1f} units")
    for take,rate,amt in rows:
        print(f"  Slab {take:6.1f} units @ Rs {rate:.2f} = Rs {amt:,.2f}")
    print(f"Energy charge     : Rs {energy:,.2f}")
    print(f"Fixed charge      : Rs {fixed:,.2f}")
    print(f"Electricity duty  : Rs {duty:,.2f}")
    print(f"ESTIMATED BILL    : Rs {total:,.2f}")
    # What-if: AC 1 hour less per day
    apps2=[Appliance(a.name,a.watts,a.hours_per_day-(1 if a.name.startswith("AC") else 0),a.days) for a in apps]
    print(f"If AC runs 1h/day less, bill drops to Rs {estimate(apps2)[4]:,.2f} "
          f"(saving Rs {total-estimate(apps2)[4]:,.2f}/month)")

if __name__ == "__main__":
    main()
