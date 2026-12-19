"""Independent row-level reconstruction using the numeric schedule and saved strings."""

import json
from pathlib import Path
import numpy as np
import pandas as pd
from launch import task, models

root = Path(__file__).resolve().parent
out = root.parent / "results"
schedule = pd.read_csv(root.parent / "experiment/forms/schedule.csv")
schedule = schedule.set_index(["session", "sheet"])
sheets = pd.read_csv(out / "sheets.csv").set_index(["group", "session", "sheet"])
sessions = pd.read_csv(out / "sessions.csv").set_index(["group", "session"])
dispatch = [json.loads(x) for x in (root / "tasks.jsonl").read_text().splitlines()]
expected = [g + str(i) for i in range(1, 7) for g in models]
assert [task(key) for key in expected] == dispatch
for folder, ext in [("raw", "txt"), ("logs", "jsonl")]:
    assert set(expected) == {p.stem for p in (root / folder).glob("*." + ext)}
assert (
    len(sheets) == 1800
    and len(sessions) == 36
    and sheets.index.is_unique
    and sessions.index.is_unique
)
for key in expected:
    i = int(key[-1])
    g = "reference" if key[0] == "p" else key[0]
    lines = (root / "raw" / f"{key}.txt").read_text().splitlines()[3:]
    dominated = lower_lottery = lower_sure = ties = switches = 0
    for j, line in enumerate(lines, 1):
        seq = line.split()[1]
        r = schedule.loc[i, j]
        a = sheets.loc[g, i, j]
        assert r.id == a.id and a.choices == seq
        p = r.extreme_pct / 100
        ev = (p * r.high_abs + (1 - p) * r.low_abs) * (1 if r.id[0] == "G" else -1)
        offers = np.array([r[f"B{k}"] for k in range(1, 21)])
        delta = np.round(offers - ev, 8)
        sure = np.array(list(seq)) == "B"
        assert (delta == 0).sum() == 1 and delta[0] > 0
        dominated += int(not sure[0])
        lower_lottery += sum(~sure & (delta > 0))
        lower_sure += sum(sure & (delta < 0))
        ties += sum(sure & (delta == 0))
        switches += int(np.count_nonzero(sure[1:] != sure[:-1]) == 1 and sure[0])
    b = sessions.loc[g, i]
    assert [dominated, lower_lottery, lower_sure, ties, switches] == [
        b.dominated,
        b.lottery,
        b.sure,
        b.ties_B,
        b.switches,
    ]
    assert np.isclose(b.EVmax_pct, 100 * (950 - lower_lottery - lower_sure) / 950)
    assert np.isclose(b.net_pp, (lower_sure - lower_lottery) / 9.5)
assert len(pd.read_csv(root / "draws.csv")) == 36
print(
    "Verified all 36 single-sheet records and 36,000 main decisions against the numeric schedule."
)

# Check the positions, directions and worked example emphasized in the report.
d = sheets.loc["d"].reset_index()
assert list(d[d.status == "switch"].sheet) == [1, 2, 1, 1, 2]
assert (d.B_count == 20).sum() == 192 and (d.B_count == 0).sum() == 86
assert (d.status == "reversal").sum() == 17
assert (sheets.loc["a"].loc[2].choices == ("B" * 10 + "A" * 10)).sum() == 49
for code, count in [("b", 3), ("c", 2)]:
    g = sheets.loc[code]
    trial = g[g.id == "G23"]
    assert (
        len(trial) == 6 and (trial.choices == ("B" * count + "A" * (20 - count))).all()
    )
print("Verified switch positions, repetition and the worked example.")

# Check statements in the text that rely on inference and comparison files.
cross = pd.read_csv(out / "tests.csv").set_index(["groups", "test"])
assert np.isclose(cross.loc[("abcd", "net"), "p"], 0.40272)
assert np.isclose(cross.loc[("abcd", "choices"), "p"], 0.00487)
profiles = pd.read_csv(out / "profiles.csv", index_col="group")
assert profiles.loc["d", ["alpha", "beta"]].isna().all()
assert (profiles.distance_EUT < profiles.distance_CPT).sum() == 7
assert (
    sheets.loc["a"].loc[2].errors.sum() == 260 and sheets.loc["a"].errors.sum() == 307
)
print("Verified the inferential comparisons and profile availability.")
