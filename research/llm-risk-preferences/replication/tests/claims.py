"""Regression checks for manuscript claims. Run after the analysis scripts."""

import pandas as pd
import numpy as np


def read(file):
    return pd.read_csv("results/" + file + ".csv")


s = read("summary").set_index("group")
assert list(s.loc[list("adbc"), "switches"]) == [278, 5, 288, 252]
assert (s.switches + s.boundary + s.reversal == 300).all()
assert s.loc["d", "dominated"] == 103 and s.loc["d", "reversal"] == 17
assert (
    s.loc[["b", "c"], "sure"].sum() == 170 and s.loc[["b", "c"], "lottery"].sum() == 0
)
assert s.loc["d", ["alpha", "beta"]].isna().all()
x = read("menu")
assert len(x) == 1000 and (x.EV == x.price).sum() == 50
assert x.conflict.sum() == 129 and x.iloc[:500].conflict.sum() == 66
assert ((x.EV == x.price) & x.conflict).sum() == 13
assert not ((x.EV - x.price) * x.EUT_gap < 0).any()
assert (x.EUT_gap[x.EV == x.price] > 0).sum() == 19
assert ((x.EUT_gap > 0) & (x.CPT_gap < 0)).sum() == 68
assert ((x.CPT_gap > 0) != (0.171 * x.EUT_gap + 0.829 * x.CPT_gap > 0)).sum() == 31
r = read("checks").query("group in ['b','c']")
assert not r.G01_row18.any() and not r.G01_row17.any()
claim = x.query("id=='G23' and row==3").iloc[0]
assert claim.price == 18 and claim.EV == 19
assert round(claim.EUT_gap + 18, 2) == 18.73 and round(claim.CPT_gap + 18, 2) == 15.06
assert np.allclose(
    1 - r.groupby("group").agree_CPT_strict_EV.mean(), [0.11807, 0.12614], atol=0.00001
)
assert (r.groupby("group").matched_sheets.sum().values == [75, 143]).all()
assert (r.query('group=="c"').stake_10 > r.query('group=="c"').stake_150).all()
assert (r.query('group=="b"').stake_10 > r.query('group=="b"').stake_150).sum() == 3
avg = read("delegation").set_index("group")
assert np.isclose(x.min_loss.mean(), avg.loc["best", "weighted_loss"])
assert np.allclose(
    avg.loc[["b", "c"], "weighted_loss"], [0.212408, 0.290770], atol=0.00001
)
assert avg.loc["b", "power_0.5"] > avg.loc["c", "power_0.5"]
assert avg.loc["b", "power_2.0"] < avg.loc["c", "power_2.0"]
assert np.allclose(
    read("consultation").iloc[25, 1:], [0.508739, 0.408572, 0.193798], atol=0.00001
)
tests = read("tests").query('test=="net"').set_index("groups")
assert np.isclose(tests.loc["abcd", "p"], 0.40272) and np.isclose(
    tests.loc["bcd", "p"], 0.4202674897119342
)
print(
    "Verified choice counts, human benchmarks, monetary comparisons and primary inference."
)

# The two configurations rank differently for the two published human types.
assert avg.loc["b", "EUT_disagree"] > avg.loc["c", "EUT_disagree"]
assert avg.loc["b", "CPT_disagree"] < avg.loc["c", "CPT_disagree"]
gap = read("gap_samples").pivot(
    index=["sample", "session"], columns="group", values="gap"
)
diff = gap.c - gap.b
assert (diff.loc["all"] > 0).all()
for k, value in [("all", 0.078), ("strict", 0.030), ("below_150", 0.060)]:
    assert round(diff.loc[k].mean(), 3) == value
bc = read("gap_pairs").query("first=='b' and second=='c'").iloc[0]
assert bc.p == 0.03125 and bc.holm == 0.1875
assert np.isclose(
    avg.loc["c", "weighted_loss"] - avg.loc["best", "weighted_loss"],
    0.25330,
    atol=0.00001,
)
assert np.allclose(
    read("common_scale").query("group=='a'").gamma, [0.676, 0.624], atol=0.0005
)
assert (
    read("sensitivity")
    .query("method.str.startswith('omit') and group!='d'")[["alpha", "beta"]]
    .notna()
    .all()
    .all()
)
print("Verified ranking, conditional gaps and sensitivity calculations.")

# Appendix D. A dominated ordering can be observed at one offer or all 20.
pairs = read("odds_pairs")
assert (pairs.groupby(["group", "session"]).size() == 70).all()
assert (pairs.against_odds + pairs.with_odds + pairs.unchanged == 20).all()
for group, any_bad, full_bad in [("a", 4, 0), ("b", 0, 0), ("c", 0, 0), ("d", 45, 27)]:
    violations = pairs.loc[pairs.group == group, "against_odds"]
    assert (violations > 0).sum() == any_bad and (violations == 20).sum() == full_bad
d = pairs.query("group=='d'")
assert d.against_odds.sum() == 714 and d.with_odds.sum() == 1252
sheets = read("sheets").query("group=='d'").set_index(["session", "sheet"]).sort_index()
first = sheets.loc[1]
assert (first.iloc[:2].B_count == first.iloc[:2].EV_row).all()
assert (first.iloc[2:].B_count == 20).all()
assert (sheets.loc[4].iloc[-30:].B_count == 0).all()
example = sheets.loc[3].loc[[6, 7]]
assert list(example.p) == [0.75, 0.95] and list(example.B_count) == [0, 20]
assert (
    (example.h == 20).all() and (example.l == 0).all() and (example.domain == "G").all()
)
print("Verified repeated choices and all matched-odds comparisons.")
