"""Within-order label permutations on whole-session outcomes."""

import itertools as it
import numpy as np
import pandas as pd


def holm(p):
    idx = np.argsort(p)
    out = np.zeros(len(p))
    out[idx] = np.minimum(
        1, np.maximum.accumulate(np.array(p)[idx] * np.arange(len(p), 0, -1))
    )
    return out


def omnibus(x):
    # 6 blocks x m models x k outcomes. Center and standardize per outcome.
    x = x - x.mean(axis=1, keepdims=True)
    x = x / np.maximum(x.std(axis=(0, 1), keepdims=True), 1.0e-12)
    n, m = x.shape[:2]
    perms = np.array(list(it.permutations(range(m))))
    exact = len(perms) ** n <= 400000
    draws = (
        np.array(list(it.product(range(len(perms)), repeat=n)))
        if exact
        else np.random.default_rng(8291).integers(0, len(perms), (99999, n))
    )
    observed = (x.sum(axis=0) ** 2).sum()
    tail = 0
    for batch in np.array_split(draws, 100):
        samples = x[np.arange(n)[None, :, None], perms[batch]]
        tail += np.sum((samples.sum(axis=1) ** 2).sum(axis=(1, 2)) >= observed - 1e-8)
    return (tail + int(not exact)) / (len(draws) + int(not exact))


def compare(frame, groups):
    # columns are outcome names, rows are indexed by session and group
    def arr(cols):
        return np.stack(
            [frame.xs(g, level="group").sort_index()[cols].values for g in groups],
            axis=1,
        )

    tests = {
        "net": ["net"],
        "choices": [k for k in frame if k.startswith("sheet_")],
        "structural": ["alpha", "beta", "gammaG", "gammaL", "deltaG", "deltaL"],
    }
    tests.update({k: [k] for k in tests["structural"]})
    out = []
    for label, cols in tests.items():
        x = arr(cols)
        out.append(
            dict(
                groups=groups,
                test=label,
                p=omnibus(x) if np.isfinite(x).all() else np.nan,
            )
        )
    if all(np.isfinite(t["p"]) for t in out[3:]):
        for row, q in zip(out[3:], holm([t["p"] for t in out[3:]])):
            row["holm_six"] = q
    signs = np.array(
        list(
            it.product(
                [-1, 1], repeat=frame.index.get_level_values("session").nunique()
            )
        )
    )
    pairs = []
    x = arr(["net"])[:, :, 0]
    for i, j in it.combinations(range(len(groups)), 2):
        diff = x[:, i] - x[:, j]
        pairs.append(
            dict(
                groups=groups,
                first=groups[i],
                second=groups[j],
                difference_pp=diff.mean() / 9.5,
                p=np.mean(abs(signs @ diff) >= abs(diff.sum())),
            )
        )
    for pair, q in zip(pairs, holm([p["p"] for p in pairs])):
        pair["holm"] = q
    return out, pairs
