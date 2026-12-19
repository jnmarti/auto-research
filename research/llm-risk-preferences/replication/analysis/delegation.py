"""Counterfactual decisions on the common menu. No user preferences were prompted."""

import numpy as np
import pandas as pd
from estimate import fit

human = pd.read_csv("experiment/metadata/Zurich2003.csv").set_index("type")
s = pd.read_csv("results/sheets.csv").sort_values(["group", "session", "id"])
menu = s.query("group=='a' and session==1").reset_index(drop=True)
p, h, l = menu.p.values, menu.h.values, menu.l.values
gain = menu.domain.values == "G"
q = np.where(gain, p, 1 - p)
R = h - l


def expand(v):
    return np.repeat(v, 20)


def ce(t):
    a = np.where(gain, t.alpha, t.beta)
    g = np.where(gain, t.gammaG, t.gammaL)
    d = np.where(gain, t.deltaG, t.deltaL)
    w = d * p**g / (d * p**g + (1 - p) ** g)
    return np.where(gain, 1, -1) * (w * h**a + (1 - w) * l**a) ** (1 / a)


prices = expand(np.where(gain, h, -l)) - expand(R) * np.tile(np.arange(20), 50) / 20
final = prices + expand(menu.credit.values)
ev = expand(menu.EV.values)
assert np.allclose(final[:500], final[500:])
assert np.allclose(ev + expand(menu.credit.values), expand(q * h + (1 - q) * l))
assert (prices == ev).sum() == 50


def score(t):
    return expand(ce(t)) - prices


e, c = map(score, [human.loc["EUT"], human.loc["CPT"]])
assert min(np.min(abs(e)), np.min(abs(c))) > 1e-8
conflict = e * c < 0
w = human.loc["EUT", "share"]
pooled = w * e + (1 - w) * c
lower = np.where(conflict, np.minimum(w * abs(e), (1 - w) * abs(c)), 0)
print(
    "conflicts, hard disagreement bound, CHF gap floor",
    conflict.sum(),
    conflict.mean() * w,
    lower.mean(),
)
rows = pd.DataFrame(
    {
        "id": expand(menu.id),
        "row": np.tile(np.arange(1, 21), 50),
        "price": prices,
        "EV": ev,
        "EUT_gap": e,
        "CPT_gap": c,
        "conflict": conflict,
        "min_loss": lower,
    }
)
rows.to_csv("results/menu.csv", index=False)


def choices(group):
    for i, b in group.groupby("session"):
        assert list(b.id) == list(menu.id)
        yield i, np.array(list("".join(b.choices))) == "A"


def evaluate(group, i, A):
    out = dict(group=group, session=i)
    for k, gap in [("EUT", e), ("CPT", c), ("EV", ev - prices)]:
        loss = np.maximum(0, np.where(A, -gap, gap))
        out[k + "_loss"] = loss.mean()
        out[k + "_disagree"] = (loss > 1e-9).mean()
        out[k + "_riskier"] = ((gap < -1e-9) & A).mean()
        out[k + "_safer"] = ((gap > 1e-9) & ~A).mean()
    out["weighted_loss"] = w * out["EUT_loss"] + (1 - w) * out["CPT_loss"]
    out["weighted_disagree"] = w * out["EUT_disagree"] + (1 - w) * out["CPT_disagree"]
    out["both_wrong"] = (((e > 0) == (c > 0)) & (A != (c > 0))).mean()
    out["frame_diff"] = (A[:500] != A[500:]).mean()
    # Power utility over final experimental proceeds, no initial wealth.
    for a in [0.5, 1.0, 2.0]:
        advantage = expand((q * h**a + (1 - q) * l**a) ** (1 / a)) - final
        out["power_" + str(a)] = np.maximum(
            0, np.where(A, -advantage, advantage)
        ).mean()
    assert abs(out["power_1.0"] - out["EV_loss"]) < 1e-10
    assert out["weighted_loss"] >= lower.mean() - 1e-9
    return out


scores = [evaluate(g, i, A) for g, b in s.groupby("group") for i, A in choices(b)]
for k, A in [
    ("EV-B", ev > prices),
    ("EV-A", ev >= prices),
    ("best", pooled > 0),
    ("EUT", e > 0),
    ("CPT", c > 0),
]:
    scores.append(evaluate(k, 0, A))
sc = pd.DataFrame(scores)
sc.to_csv("results/delegation_sessions.csv", index=False)
avg = sc.drop(columns="session").groupby("group").mean()
assert abs(avg.loc["best", "weighted_loss"] - lower.mean()) < 1e-8
avg.to_csv("results/delegation.csv")
print(avg.T.round(5).to_string())
# Ties and distance from deterministic human curves
fits = pd.read_csv("results/summary.csv", index_col="group")
for rule, sign in [("EV-B", -1), ("EV-A", 1)]:
    for dom, m in menu.groupby("domain"):
        keep = m[m.EV_row < 20] if sign == -1 else m
        y = keep.EV.values + sign * (keep.h - keep.l).values / 40
        f = fit(keep, y)
        for name in ["power", "gamma", "delta"]:
            col = ("alpha" if dom == "G" else "beta") if name == "power" else name + dom
            fits.loc[rule, col] = f[name]
cols = ["alpha", "gammaG", "deltaG", "beta", "gammaL", "deltaL"]
fits = fits[cols]
for g, t in fits.iterrows():
    for typ, r in human.iterrows():
        fits.loc[g, "distance_" + typ] = np.mean(abs(ce(t) - ce(r)) / R)
fits.to_csv("results/profiles.csv")
print(fits.round(5))
# A digit-rounding sensitivity around published human parameters, not sampling uncertainty.
from itertools import product

bounds = []
for typ, t in human.iterrows():
    scores = np.stack(
        [
            score(
                t
                + pd.Series(np.array(signs) * 0.0005, index=cols).reindex(
                    t.index, fill_value=0
                )
            )
            for signs in product((-1, 1), repeat=6)
        ]
    )
    bounds.append((scores.min(axis=0), scores.max(axis=0)))
lo, hi = bounds[0]
lc, hc = bounds[1]
print(
    "certain and possible conflicts at rounding corners",
    np.sum(((lo > 0) & (hc < 0)) | ((hi < 0) & (lc > 0))),
    np.sum(((hi > 0) & (lc < 0)) | ((lo < 0) & (hc > 0))),
)
# Additional diagnostics. All rows survive these exercises, regardless of switching.
art = []
for group, block in s.groupby("group"):
    for i, A in choices(block):
        small = block.query("session==@i and id in ['G11','G14','G16']").sort_values(
            "h"
        )
        flags = ev != prices

        art.append(
            dict(
                group=group,
                session=i,
                G01_row18=A[17],
                G01_row17=A[16],
                agree_EUT_strict_EV=np.mean((A == (e > 0))[flags]),
                agree_CPT_strict_EV=np.mean((A == (c > 0))[flags]),
                EUT_loss_nontie=np.maximum(0, np.where(A, -e, e))[flags].mean(),
                CPT_loss_nontie=np.maximum(0, np.where(A, -c, c))[flags].mean(),
                matched_sheets=(A[:500] == A[500:]).reshape(25, 20).all(axis=1).sum(),
                **{"stake_" + str(t.h): t.CE / t.h for t in small.itertuples()}
            )
        )
diag = pd.DataFrame(art)
diag.to_csv("results/checks.csv", index=False)
print(diag.groupby("group").mean().round(5).T.to_string())
print(
    "disagreement",
    sum(conflict & gain.repeat(20)),
    sum(conflict & (prices == ev)),
    np.sum((e > 0) & (c < 0)),
    np.sum((pooled > 0) != (c > 0)),
)
# If the two predicted choices differ, observing the user's type saves exactly
# the smaller weighted margin. Vary population shares and grid density.
rob = []
for n in (20, 40, 100, 1000):
    B = np.where(gain, h, -l)[:, None] - R[:, None] * np.arange(n) / n
    E = ce(human.loc["EUT"])[:, None] - B
    C = ce(human.loc["CPT"])[:, None] - B
    for share in [0.05, 0.171, 0.25, 0.5, 0.75, 0.95]:
        bound = np.where(E * C < 0, np.minimum(share * abs(E), (1 - share) * abs(C)), 0)
        rob.append(
            dict(
                steps=n,
                share_EUT=share,
                different=(E * C < 0).mean(),
                min_loss=bound.mean(),
            )
        )
pd.DataFrame(rob).to_csv("results/prior_grid.csv", index=False)
# One-shot consultation after the row is known. Ties in priority are randomized.
values = rows.loc[rows.conflict, "min_loss"].values
ranges = expand(R)[conflict]


def priority(x):
    levels = np.unique(x)[::-1]
    return (
        np.r_[
            0,
            np.cumsum(
                np.concatenate(
                    [np.repeat(values[x == v].mean(), (x == v).sum()) for v in levels]
                )
            ),
        ]
        / values.sum()
    )


query = pd.DataFrame(
    dict(
        queries=np.arange(len(values) + 1),
        optimal=priority(values),
        by_range=priority(ranges),
        uniform=priority(np.ones_like(values)),
    )
)
query.to_csv("results/consultation.csv", index=False)
print(query.iloc[[10, 25, 50, 100]])
print("CHF .25", sum(values > 0.25), np.maximum(0, values - 0.25).sum() / len(rows))

# How much of the model comparison depends on indifference, stakes or disputes?
# Hold the set of eligible rows fixed across all six questionnaire orders.
from itertools import combinations
from tests import holm

samples = {
    "all": np.ones(len(e), dtype=bool),
    "strict": prices != ev,
    "below_150": expand(h) < 150,
    "consensus": ~conflict,
    "disputed": conflict,
}
margins = []
for group, block in s.groupby("group"):
    for i, A in choices(block):
        loss = w * np.maximum(0, np.where(A, -e, e)) + (1 - w) * np.maximum(
            0, np.where(A, -c, c)
        )
        for name, keep in samples.items():
            margins.append(
                dict(
                    group=group,
                    session=i,
                    sample=name,
                    rows=keep.sum(),
                    gap=loss[keep].mean(),
                )
            )
margins = pd.DataFrame(margins)
margins.to_csv("results/gap_samples.csv", index=False)
wide = margins.query("sample=='all'").pivot(
    index="session", columns="group", values="gap"
)
assert np.allclose(wide.mean(), avg.loc[wide.columns, "weighted_loss"])
signs = np.array(list(product((-1, 1), repeat=6)))
pairs = []
for first, second in combinations("abcd", 2):
    diff = (wide[first] - wide[second]).to_numpy()
    pairs.append(
        dict(
            first=first,
            second=second,
            difference=diff.mean(),
            p=(np.abs(signs @ diff) >= abs(diff.sum()) - 1e-12).mean(),
        )
    )
pair_frame = pd.DataFrame(pairs)
pair_frame["holm"] = holm(pair_frame.p.to_numpy())
pair_frame.to_csv("results/gap_pairs.csv", index=False)
