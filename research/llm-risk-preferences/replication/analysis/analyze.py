"""Reconstruct session records, estimate one-class profiles and run matched tests."""

from data import collect
import numpy as np
import pandas as pd
from estimate import fit
from tests import compare

groups = {
    "a": "5.6-Luna",
    "b": "6.1-Sol",
    "c": "6.3-Astra",
    "d": "6-Luna",
    "x": "5.6-Sol (requested)",
    "reference": "Inherited default",
}


def calc(d, method="CE"):
    """Report no point fit when a profiled scale may collapse or optimization fails."""
    row = {}
    for domain, t in d.dropna(subset=[method]).groupby("domain"):
        if method == "closest" and (t.groupby("session").errors.sum() == 0).any():
            row["singular" + domain] = True
            continue
        # With <=3 observations a session's three shape parameters can
        # interpolate its CEs and send its profiled noise scale to zero.
        row["n" + domain] = len(t)
        row["sessions" + domain] = t.session.nunique()
        if t.groupby("session").size().min() <= 3:
            row["flag" + domain] = "sparse session"
            continue
        if t.p.nunique() < 2 or t.B_count.nunique() < 2:
            row["flag" + domain] = "insufficient variation"
            continue
        try:
            reg = fit(t, t[method].values)
        except AssertionError:
            row["flag" + domain] = "no verified interior optimum"
            continue
        if min(v for k, v in reg.items() if k.startswith("xi")) < 1e-7:
            row["flag" + domain] = "degenerate residual scale"
            continue
        row["alpha" if domain == "G" else "beta"] = reg["power"]
        for name in ["gamma", "delta", "n", "logLik", "rmse_range"] + [
            k for k in reg if k.startswith("xi")
        ]:
            row[name + domain] = reg[name]
    return row


def stats(d):
    return dict(
        switches=d.CE.count(),
        dominated=d.choices.str.startswith("A").sum(),
        EVmax_pct=100 * (1 - d.errors.sum() / (len(d) * 19)),
        sure=d.sure.sum(),
        lottery=d.lottery.sum(),
        net=d.sure.sum() - d.lottery.sum(),
        net_pp=(d.sure.sum() - d.lottery.sum()) * 100 / (len(d) * 19),
        ties_B=sum(d.tie == "B"),
        EV_sheets=d.EV_consistent.sum(),
        boundary=sum(d.status == "boundary"),
        reversal=sum(d.status == "reversal"),
        **calc(d)
    )


summ = []
sess = []
checks = []
all_data = []
for g, label in groups.items():
    d = collect(g)
    d["group"] = g
    d["sure"] = [t.choices[t.EV_row :].count("B") for t in d.itertuples()]
    d["lottery"] = d.errors - d.sure
    all_data.append(d)
    summ.append(dict(group=g, model=label, **stats(d)))
    for i, t in d.groupby("session"):
        sess.append(
            dict(
                group=g,
                session=i,
                **stats(t),
                **{"sheet_" + k: v for k, v in zip(t.id, t.B_count)}
            )
        )
        checks.append(dict(group=g, method="omit_" + str(i), **calc(d[d.session != i])))
    if not d.CE.notna().any():
        continue
    checks.append(dict(group=g, method="boundary", **calc(d, "CE_extended")))
    d["closest"] = d.EV.clip(lower=d.lower, upper=d.upper).where(d.status != "reversal")
    checks.append(dict(group=g, method="closest", **calc(d, "closest")))


def save(name, rows):
    t = pd.DataFrame(rows)
    t.to_csv("results/" + name + ".csv", index=False)
    return t


d = pd.concat(all_data, ignore_index=True)
save("sheets", d)
summary = save("summary", summ)
cols = [
    "group",
    "sure",
    "lottery",
    "net_pp",
    "ties_B",
    "EV_sheets",
    "boundary",
    "reversal",
    "alpha",
    "gammaG",
    "deltaG",
    "beta",
    "gammaL",
    "deltaL",
]
print(summary[cols].round(4).to_string(index=False))
save("sensitivity", checks)
frame = save("sessions", sess).set_index(["session", "group"])
print(frame.net.unstack())
comparisons = ["abcd", "abcdx", "bcd", "abc", "abcx"]
om = []
pa = []
for code in comparisons:
    a, b = compare(frame, code)
    om.extend(a)
    pa.extend(b)
print(save("tests", om))
print(save("pairs", pa))
# Exploratory complete-block tests and rank-based comparison.
from scipy.stats import rankdata
from tests import omnibus

extra = []
for code in comparisons:
    sub = frame.loc[frame.index.get_level_values("group").isin(list(code))]
    wide = sub.net.unstack()[list(code)]
    ok = sub[["alpha", "beta"]].notna().all(axis=1).unstack()[list(code)].all(axis=1)
    complete = sub.loc[sub.index.get_level_values("session").isin(ok.index[ok])]
    tests, _ = compare(complete, code) if ok.sum() >= 2 else ([], [])
    for t in tests:
        extra.append(dict(**t, orders=" ".join(map(str, ok.index[ok]))))
    ranks = rankdata(wide.to_numpy(), axis=1)
    extra.append(
        dict(
            groups=code,
            test="rank_net",
            orders="1 2 3 4 5 6",
            p=omnibus(ranks[:, :, None]),
        )
    )
print(save("exploratory", extra).round(5).to_string(index=False))
from tests import holm
from itertools import combinations

pairfits = []
for gs in comparisons:
    family = []
    for g, h in combinations(gs, 2):
        cols = ["alpha", "beta", "gammaG", "gammaL", "deltaG", "deltaL"]
        x = np.stack(
            [frame.xs(k, level="group").sort_index()[cols].values for k in [g, h]],
            axis=1,
        )
        x = x[np.isfinite(x).all(axis=(1, 2))]
        family.append(
            dict(
                family=gs,
                pair=g + h,
                blocks=len(x),
                p=omnibus(x) if len(x) >= 2 else np.nan,
            )
        )
    for row, v in zip(
        family, holm([a["p"] if np.isfinite(a["p"]) else 1 for a in family])
    ):
        row["holm"] = v if np.isfinite(row["p"]) else np.nan
    pairfits.extend(family)
print(save("profile_pairs", pairfits))
# Exploratory response diagnostics. Preserve net as the pre-specified outcome.
diagnostics = []
details = []
from itertools import product

for gs in comparisons:
    for outcome in ["switches", "dominated", "EVmax_pct"]:
        vals = frame[outcome].unstack()[list(gs)].values
        diagnostics.append(
            dict(groups=gs, feature=outcome, p=omnibus(vals[:, :, None]))
        )
        rows = []
        for i, j in combinations(range(len(gs)), 2):
            diff = vals[:, i] - vals[:, j]
            p = (
                abs(np.array(list(product([-1, 1], repeat=6))) @ diff)
                >= abs(diff.sum()) - 1e-9
            ).mean()
            rows.append(
                dict(
                    groups=gs,
                    feature=outcome,
                    pair=gs[i] + gs[j],
                    mean_diff=diff.mean(),
                    p=p,
                )
            )
        for t, z in zip(rows, holm([r["p"] for r in rows])):
            t["holm_pairs"] = z
        details.extend(rows)
    for t, z in zip(diagnostics[-3:], holm([r["p"] for r in diagnostics[-3:]])):
        t["holm_three"] = z
print(save("diagnostics", diagnostics))
save("diagnostic_pairs", details)
