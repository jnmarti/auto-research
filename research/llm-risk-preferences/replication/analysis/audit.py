"""Cross-check recorded responses against literal forms and payments independently."""

import json, subprocess, sys, tempfile
from pathlib import Path
import pandas as pd
import numpy as np
from sequential.launch import task
from estimate import fit

base = Path("experiment")
meta = Path("sequential")
orders = base / "forms"
with tempfile.TemporaryDirectory() as tmp:
    (Path(tmp) / "forms").mkdir()
    subprocess.run(
        [sys.executable, str((base / "design.py").resolve())], cwd=tmp, check=True
    )
    for f in orders.iterdir():
        assert f.read_bytes() == (Path(tmp) / "forms" / f.name).read_bytes()
tasks = list(map(json.loads, (meta / "tasks.jsonl").read_text().splitlines()))
assert len(tasks) == 36
all_draws = pd.read_csv(meta / "draws.csv")
assert len(all_draws) == 36
raw = pd.read_csv("results/sheets.csv")
assert len(raw) == 1800
for group, df in raw.groupby("group"):
    assert len(df) == 300
    for i, session in df.groupby("session"):
        key = ("p" if group == "reference" else group) + str(i)
        assert task(key) in tasks
        ans = (meta / "raw" / f"{key}.txt").read_text().splitlines()
        assert len(ans) == 53 and ans[0] == "9 20"
        for k in (1, 2):
            a, b = ans[k].split()
            assert a == f"T{k}" and len(b) == 20 and set(b) <= set("AB")
        forms = (orders / f"{i}.txt").read_text().splitlines()
        assert len(forms) == 50
        for t in session.itertuples():
            form = forms[t.sheet - 1]
            assert ans[t.sheet + 2].split() == [f"{t.sheet:02}", t.choices]
            assert len(t.choices) == 20 and set(t.choices) <= set("AB")
            assert (
                f"{t.h} with {round(100*t.p)}% or {t.l} with {100-round(100*t.p)}%"
                in form
            )
            prices = np.array(list(map(float, form.split(" B: ")[1].split())))
            assert prices[t.EV_row - 1] == t.EV
            assert (
                sum(
                    (v < t.EV and c == "B") or (v > t.EV and c == "A")
                    for v, c in zip(prices, t.choices)
                )
                == t.errors
            )
            if t.status == "switch":
                assert t.CE == (prices[t.B_count - 1] + prices[t.B_count]) / 2
        draw = all_draws.query("group==@group and session==@i").iloc[0]
        t = session.iloc[draw.sheet - 1]
        assert t.choices[draw.row - 1] == draw.choice
        A = (t.h if draw.roll <= round(t.p * 100) else t.l) * (
            1 if t.domain == "G" else -1
        )
        B = float(forms[draw.sheet - 1].split(" B: ")[1].split()[draw.row - 1])
        assert draw.payoff == t.credit + (A if draw.choice == "A" else B)
# Refit a synthetic sample at known parameters.
m = raw.query('group=="b" and domain=="G"')
a, g, t = 0.81, 0.68, 1.17
w = t * m.p**g / (t * m.p**g + (1 - m.p) ** g)
y = (w * m.h**a + (1 - w) * m.l**a) ** (1 / a)
y += np.random.default_rng(178).normal(0, 0.001, len(m)) * (m.h - m.l)
f = fit(m, y.values)
assert np.allclose([f["power"], f["gamma"], f["delta"]], [a, g, t], atol=0.01)
print(
    "All 36 records, 36 hypothetical draws, literal forms, agent tasks and synthetic recovery verified."
)
from experiment.draw import resolve

for draw in all_draws.itertuples():
    t = raw.loc[
        (raw.group == draw.group)
        & (raw.session == draw.session)
        & (raw.sheet == draw.sheet)
    ].iloc[0]
    assert resolve(t, draw.row, draw.roll)["payoff"] == draw.payoff
