"""Paired-by-order format comparisons. These are different sessions across waves."""

import itertools
from pathlib import Path
import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent
out = BASE / "results"
batch = BASE.parent / "archive/batch-results"
main = ["a", "d", "b", "c"]
allgroups = main + ["x", "reference"]


def holm(pvalues):
    p = np.asarray(pvalues)
    idx = np.argsort(p)
    results = np.zeros(len(p))
    results[idx] = np.minimum(
        1, np.maximum.accumulate(p[idx] * np.arange(len(p), 0, -1))
    )
    return results


signs = np.asarray(list(itertools.product([-1, 1], repeat=6)))


def read(folder):
    t = (
        pd.read_csv(folder / "sessions.csv")
        .set_index(["group", "session"])
        .sort_index()
    )
    loss = (
        pd.read_csv(folder / "delegation_sessions.csv")
        .query("session>0")
        .set_index(["group", "session"])
    )
    t = t.join(loss, how="left", validate="one_to_one")
    assert len(t) == 36 and t.weighted_loss.notna().all()
    assert (t.switches + t.reversal + t.boundary == 50).all()
    return t


old, new = map(read, [batch, out])
assert old.index.equals(new.index)
est = []
for metric in [
    "switches",
    "dominated",
    "EVmax_pct",
    "net_pp",
    "ties_B",
    "reversal",
    "weighted_loss",
    "CPT_disagree",
    "EUT_disagree",
    "power_0.5",
    "power_1.0",
    "power_2.0",
]:
    rows = []
    for key in allgroups:
        before = old.loc[key][metric].values
        after = new.loc[key][metric].values
        change = after - before
        p = np.mean(np.abs(signs @ change) >= abs(change.sum()) - 1.0e-9)
        rows.append(
            dict(
                metric=metric,
                group=key,
                batch=before.mean(),
                single=after.mean(),
                change=change.mean(),
                min_change=change.min(),
                max_change=change.max(),
                increased=sum(change > 0),
                decreased=sum(change < 0),
                p_two_sided=p,
            )
        )
    for item, v in zip(rows[:4], holm([x["p_two_sided"] for x in rows[:4]])):
        item["holm_four"] = v
    est.extend(rows)
summary = pd.DataFrame(est)
summary.to_csv(out / "format.csv", index=False)
print(summary.head(16).round(4).to_string(index=False))
ds = []
for name, path in [("batch", batch), ("single", out)]:
    df = pd.read_csv(path / "sheets.csv")
    assert df.shape[0] == 1800
    df["dominated"] = df.choices.str.startswith("A")
    df["switch"] = df.status == "switch"
    df["block"] = 1 + (df.sheet - 1) // 10
    ds.append(df.assign(wave=name))
before, after = ds
pd.testing.assert_frame_equal(
    before[["session", "sheet", "id", "EV", "p", "group"]],
    after[["session", "sheet", "id", "EV", "p", "group"]],
)
pd.concat(ds).groupby(["wave", "group", "block"]).agg(
    switches=("switch", "sum"),
    dominated=("dominated", "sum"),
    lower_EV=("errors", "sum"),
).to_csv(out / "order_blocks.csv")
# For each label, report the response patterns in each session. A repeated
# midpoint can generate an apparently usable switch without responding to price.
pat = []
for (g, i), part in after.groupby(["group", "session"]):
    freq = part.choices.value_counts()
    pat.append(
        dict(
            group=g,
            session=i,
            modal_pattern=freq.index[0],
            max_frequency=freq.iloc[0],
            unique_patterns=len(freq),
            unique_switches=part[part.switch].B_count.nunique(),
            all_B=sum(part.B_count == 20),
            all_A=sum(part.B_count == 0),
        )
    )
pd.DataFrame(pat).to_csv(out / "patterns.csv", index=False)
# Exploratory responsiveness. Every session contains all 50 sheets, so a
# within-session slope does not depend on session order or an EV tie intercept.
from analysis.estimate import fit

slopes = []
for name, df in [("batch", before), ("single", after)]:
    for (g, i), t in df.groupby(["group", "session"]):
        centered = t.EV_row - t.EV_row.mean()
        slope = (centered * t.B_count).sum() / (centered**2).sum()
        slopes.append(
            dict(
                wave=name,
                group=g,
                session=i,
                slope=slope,
                commonest=t.choices.value_counts().max(),
            )
        )
pd.DataFrame(slopes).to_csv(out / "response_slopes.csv", index=False)
# Alternative specification for sparse individual scales. Estimate one noise
# scale in units of the lottery range per group and domain, identical for all runs.
pooled = []
for (g, dom), t in after[after.switch].groupby(["group", "domain"]):
    result = dict(
        group=g,
        domain=dom,
        observations=len(t),
        sessions=t.session.nunique(),
        probabilities=t.p.nunique(),
        switch_locations=t.B_count.nunique(),
    )
    if len(t) > 3 and t.p.nunique() >= 2 and t.B_count.nunique() >= 2:
        try:
            f = fit(t.assign(session=1), t.CE.values)
            assert f["xi1"] > 1e-7
            result.update(f)
        except AssertionError:
            result["flag"] = "No verified interior solution"
    else:
        result["flag"] = "Insufficient variation"
    pooled.append(result)
pd.DataFrame(pooled).to_csv(out / "common_scale.csv", index=False)
