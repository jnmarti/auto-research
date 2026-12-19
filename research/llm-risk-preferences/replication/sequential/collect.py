"""Verify sequential collection, replay stored payouts and run the existing estimation scripts."""

import json
import re
import subprocess
import sys
from pathlib import Path

import pandas as pd
from experiment.draw import resolve
from experiment.design import sheets, show

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FORM = ROOT / "experiment/forms"
groups = {"a": "a", "b": "b", "c": "c", "d": "d", "x": "x", "p": "reference"}


def validate(key):
    i = int(key[-1])
    labels = ["T1", "T2"] + [f"{j:02}" for j in range(1, 51)]
    records = (HERE / "raw" / f"{key}.txt").read_text().splitlines()
    assert records[0] == "9 20" and len(records) == 53
    for lab, answer in zip(labels, records[1:]):
        assert re.fullmatch(lab + " [AB]{20}", answer)
    literal = (FORM / f"{i}.txt").read_text().splitlines()
    assert literal == [
        f"{j:02} " + show(*lottery) for j, lottery in enumerate(sheets(i), 1)
    ]
    events = [
        json.loads(e) for e in (HERE / "logs" / f"{key}.jsonl").read_text().splitlines()
    ]
    assert not events[0]["accepted"] and events[0]["next"] == 0
    count = 0
    for e in events:
        count += e["accepted"]
        assert e["next"] == count
    assert count == 53
    return {"key": key, "submitted": count, "redisplays": len(events) - count - 1}


def payouts(data):
    path = HERE / "draws.csv"
    recorded = pd.read_csv(path)
    draws = []
    for (g, i), session in data.groupby(["group", "session"]):
        row = recorded.query("group==@g and session==@i").iloc[0]
        out = resolve(session[session.sheet == row.sheet].iloc[0], row.row, row.roll)
        draws.append(dict(group=g, **out))
    pd.testing.assert_frame_equal(pd.DataFrame(draws), recorded, check_dtype=False)


def main():
    destination = ROOT / "results"
    destination.mkdir(exist_ok=True)
    audit = [validate(g + str(i)) for g in groups for i in range(1, 7)]
    pd.DataFrame(audit).to_csv(destination / "submissions.csv", index=False)
    for program in ["analyze", "delegation"]:
        subprocess.run(
            [sys.executable, str(ROOT / "analysis" / f"{program}.py")],
            cwd=ROOT,
            check=True,
        )
    payouts(pd.read_csv(destination / "sheets.csv"))


if __name__ == "__main__":
    main()
