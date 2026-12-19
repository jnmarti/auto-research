"""Recompute the two- and three-type Zurich rows without running the original code."""
from collections import defaultdict
from csv import DictReader, writer
from math import fsum, isclose
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent / "replication"
# Bruhin, Fehr-Duda and Epper (2010), Table VI, Zurich 2003:
# name, weight, gain exponent/curvature/elevation, loss exponent/curvature/elevation
THREE = [
    ("EUT", .167, .954, .944, .930, 1.006, .885, 1.024),
    ("CPT-I", .273, 1.007, .302, .622, 1.237, .304, 1.371),
    ("CPT-II", .560, 1.075, .467, .944, 1.091, .459, .897),
]


def load_orders():
    orders = defaultdict(dict)
    with (ROOT / "experiment/forms/schedule.csv").open(newline="") as fh:
        for r in DictReader(fh):
            order, sheet = int(r["session"]), int(r["sheet"])
            assert sheet not in orders[order]
            orders[order][sheet] = (
                r["id"], float(r["extreme_pct"]) / 100, float(r["high_abs"]),
                float(r["low_abs"]), tuple(float(r[f"B{i}"]) for i in range(1, 21)),
            )
    assert set(orders) == set(range(1, 7))
    for order in orders.values():
        assert set(order) == set(range(1, 51))
        assert sorted(order.values()) == sorted(orders[1].values())
    return dict(orders)


def load_choices(prefix, order):
    raw = (ROOT / f"sequential/raw/{prefix}{order}.txt").read_text()
    matches = re.findall(r"(?m)^(\d\d) ([AB]{20})\s*$", raw)
    assert len(matches) == 50 and {int(k) for k, _ in matches} == set(range(1, 51))
    return {int(k): s for k, s in matches}


def ce(profile, gain, p, high, low):
    params = profile[2:5] if gain else profile[5:8]
    exponent, shape, elevation = params
    w = elevation * p**shape / (elevation * p**shape + (1 - p)**shape)
    result = (w * high**exponent + (1 - w) * low**exponent)**(1 / exponent)
    return result if gain else -result


def stats(profiles, orders):
    assert isclose(fsum(t[1] for t in profiles), 1)
    floors, costs, disagreements = [], defaultdict(list), defaultdict(list)
    disputes = 0
    for order_index, order in orders.items():
        choices = {p: load_choices(p, order_index) for p in ("b", "c")}
        for sheet, (name, p, high, low, prices) in order.items():
            equivalents = [ce(t, name.startswith("G"), p, high, low) for t in profiles]
            for i, price in enumerate(prices):
                d = [v - price for v in equivalents]
                loss_a = fsum(t[1] * max(0, -v) for t, v in zip(profiles, d))
                loss_b = fsum(t[1] * max(0, v) for t, v in zip(profiles, d))
                if order_index == 1:
                    floors.append(min(loss_a, loss_b))
                    disputes += min(d) < 0 < max(d)
                for prefix in choices:
                    a = choices[prefix][sheet][i] == "A"
                    costs[prefix].append(loss_a if a else loss_b)
                    costs[prefix + "1"].append(max(0, -d[0] if a else d[0]))
                    disagreements[prefix].append(d[0] < 0 if a else d[0] > 0)
    assert len(floors) == 1000 and all(len(v) == 6000 for v in costs.values())
    mean = lambda xs: fsum(xs) / len(xs)
    return [
        len(profiles), disputes, mean(floors),
        100 * fsum(sorted(floors, reverse=True)[:25]) / fsum(floors),
        mean(costs["b"]), mean(costs["c"]), mean(costs["b1"]), mean(costs["c1"]),
        100 * mean(disagreements["b"]), 100 * mean(disagreements["c"]),
    ]


def main():
    with (ROOT / "experiment/metadata/Zurich2003.csv").open(newline="") as fh:
        two = [(r["type"], *(float(r[k]) for k in
                 ("share", "alpha", "gammaG", "deltaG", "beta", "gammaL", "deltaL")))
               for r in DictReader(fh)]
    orders = load_orders()
    out = writer(sys.stdout, lineterminator="\n")
    out.writerow(("types", "disputed_rows", "best_common_CHF", "top_25_percent",
                  "sol_CHF", "astra_CHF", "sol_near_linear_CHF",
                  "astra_near_linear_CHF", "sol_near_linear_disagreement_percent",
                  "astra_near_linear_disagreement_percent"))
    for profiles, expected in ((two, (129, .0374677470573)), (THREE, (198, .0876054698382))):
        row = stats(profiles, orders)
        assert row[1] == expected[0] and isclose(row[2], expected[1], rel_tol=1e-10)
        out.writerow(row[:2] + [f"{x:.8f}" for x in row[2:]])


if __name__ == "__main__":
    main()
