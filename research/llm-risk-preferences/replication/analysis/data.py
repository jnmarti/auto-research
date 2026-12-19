from experiment.design import sheets, grid
from pathlib import Path
import numpy as np, pandas as pd


def collect(group):
    prefix = "p" if group == "reference" else group
    obs = []
    for i in range(1, 7):
        lines = (Path("sequential/raw") / f"{prefix}{i}.txt").read_text().splitlines()
        assert len(lines) == 53 and lines[0].split() == ["9", "20"]
        for j, (key, p, h, l) in enumerate(sheets(i), 1):
            num, s = lines[j + 2].split()
            assert int(num) == j and len(s) == 20 and set(s) <= set("AB")
            g = key[0] == "G"
            r = h - l
            ev = (1 if g else -1) * (l + p * r / 100)
            t = (100 - p if g else p) // 5  # zero-based index of EV
            b = s.count("B")
            assert float(grid(key, h, l)[t]) == ev
            err = sum(c != "B" for c in s[:t]) + sum(c != "A" for c in s[t + 1 :])
            status = (
                "reversal" if "AB" in s else "boundary" if b in [0, 20] else "switch"
            )
            top = h if g else -l
            upper = top - max(0, b - 1) * r / 20
            lower = top - min(20, b) * r / 20
            if status == "reversal":
                upper = lower = np.nan
            ce = (lower + upper) / 2
            obs.append(
                dict(
                    session=i,
                    sheet=j,
                    id=key,
                    domain=key[0],
                    pair=key[1:],
                    p=p / 100,
                    h=h,
                    l=l,
                    credit=0 if g else h + l,
                    choices=s,
                    B_count=b,
                    status=status,
                    EV=ev,
                    EV_row=t + 1,
                    tie=s[t],
                    errors=err,
                    EV_consistent=err == 0,
                    lower=lower,
                    upper=upper,
                    CE=ce if status == "switch" else np.nan,
                    CE_extended=ce,
                    RRP=(ev - ce) / abs(ev) if status == "switch" else np.nan,
                )
            )
    return pd.DataFrame(obs)
