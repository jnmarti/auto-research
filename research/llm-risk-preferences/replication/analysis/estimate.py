"""Profile normal likelihood for one class, separate domains."""

import numpy as np, pandas as pd
from scipy.special import expit, logit
from scipy.optimize import minimize


def fit(d, y):
    h, l, p = d.h.values, d.l.values, d.p.values
    ids, ix = np.unique(d.session, return_inverse=True)
    counts = np.bincount(ix)
    scale = h / (h - l)
    ratio = l / h
    logr = np.log(np.where(ratio > 0, ratio, 1.0))
    lp = logit(p)

    def calc(logpars, details=False):
        a, g, t = np.exp(logpars)
        w = expit(logpars[2] + g * lp)
        z = ratio**a
        v = w + (1 - w) * z
        pred = v ** (1 / a)
        e = (pred - np.abs(y) / h) * scale
        var = np.bincount(ix, weights=e * e) / counts
        if details:
            return np.sqrt(var), e
        obj = 0.5 * counts @ np.log(var)
        common = (e / var[ix]) * scale * pred / a
        dw = (1 - z) * w * (1 - w) / v
        grad = np.array(
            [
                common @ ((1 - w) * z * a * logr / v - np.log(v)),
                common @ (dw * g * lp),
                common @ dw,
            ]
        )
        return obj, grad

    runs = [
        minimize(
            calc,
            np.log(init),
            method="L-BFGS-B",
            jac=True,
            bounds=[(-4, 4)] * 3,
            options={"ftol": 1e-14, "gtol": 1e-8},
        )
        for init in [(1, 1, 1), (0.6, 0.7, 0.8), (1.5, 1.2, 1.4), (0.85, 1.1, 1.3)]
    ]
    best = min(runs, key=lambda r: r.fun)
    assert np.max(abs(best.jac)) < 0.005 and np.max(abs(best.x)) < 3.99
    a, g, t = np.exp(best.x)
    xi, e = calc(best.x, True)
    ll = -best.fun - len(d) * 0.5 * (1 + np.log(2 * np.pi)) - np.log(h - l).sum()
    return dict(
        n=len(d),
        power=a,
        gamma=g,
        delta=t,
        logLik=ll,
        rmse_range=np.sqrt(np.mean(e * e)),
        **{"xi" + str(i): s for i, s in zip(ids, xi)}
    )
