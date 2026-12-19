"""Render tables from both waves. Run from repository root."""

from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch

base = Path(__file__).resolve().parent
out = base / "results"
batch = base.parent / "archive/batch-results"
old = pd.read_csv(batch / "summary.csv", index_col="group")
new = pd.read_csv(out / "summary.csv", index_col="group")
profile = pd.read_csv(out / "profiles.csv", index_col="group")
people = pd.read_csv(
    base.parent / "experiment/metadata/Zurich2003.csv", index_col="type"
)
table = pd.read_csv(out / "format.csv").set_index(["metric", "group"])
names = {
    "a": "5.6-Luna",
    "d": "6-Luna",
    "b": "6.1-Sol",
    "c": "6.3-Astra",
    "x": "5.6-Sol*",
    "reference": "Default",
}


def fmt(z, precision=3):
    return f"{z:.{precision}f}" if np.isfinite(z) else "---"


def save(stem, rows):
    (out / (stem + ".tex")).write_text(
        "".join(" & ".join(map(str, row)) + r" \\" + "\n" for row in rows)
    )


save(
    "performance",
    [
        [
            names[g],
            old.loc[g, "switches"],
            new.loc[g, "switches"],
            old.loc[g, "dominated"],
            new.loc[g, "dominated"],
            fmt(old.loc[g, "EVmax_pct"], 2),
            fmt(new.loc[g, "EVmax_pct"], 2),
            fmt(new.loc[g, "net_pp"], 2),
        ]
        for g in names
    ],
)
save(
    "tests",
    [
        [names[g]]
        + [
            fmt(table.loc[(k, g), "p_two_sided"], 5)
            for k in ["switches", "dominated", "EVmax_pct", "net_pp", "weighted_loss"]
        ]
        for g in names
    ],
)
sessions = pd.read_csv(out / "sessions.csv")
save(
    "counts",
    [
        [names[g]]
        + list(sessions[sessions.group == g].switches)
        + [new.loc[g, "boundary"], new.loc[g, "reversal"], new.loc[g, "ties_B"]]
        for g in names
    ],
)
cols = ["alpha", "gammaG", "deltaG", "beta", "gammaL", "deltaL"]
both = pd.concat([profile, people])
save(
    "estimates",
    [
        [names.get(g, g)] + [fmt(both.loc[g, col]) for col in cols]
        for g in [*names, "EV-B", "EV-A", "EUT", "CPT"]
    ],
)
loss = pd.read_csv(out / "delegation.csv", index_col="group")
past = pd.read_csv(batch / "delegation.csv", index_col="group")
save(
    "human",
    [
        [names.get(g, g)]
        + [
            fmt(loss.loc[g, k] * 100, 2)
            for k in ("EUT_disagree", "CPT_disagree", "CPT_riskier", "CPT_safer")
        ]
        + [fmt(loss.loc[g, k]) for k in ("EUT_loss", "CPT_loss")]
        + [fmt(t.loc[g, "weighted_loss"]) for t in (past, loss)]
        for g in [*names, "EV-B", "EV-A"]
    ],
)
plt.rcParams.update(
    {
        "font.family": "serif",
        "font.serif": ["Liberation Serif", "DejaVu Serif"],
        "pdf.fonttype": 42,
        "font.size": 10,
        "axes.spines.right": False,
        "axes.spines.top": False,
        "axes.linewidth": 0.6,
        "axes.edgecolor": ".45",
        "xtick.major.size": 3,
        "ytick.major.size": 3,
    }
)
colors = ["#dce8f0", "#30858b", "#243448", "#c55226"]
f, axs = plt.subplots(1, 2, figsize=(7.25, 4.1), sharey=True)
for j, (where, title) in enumerate(
    [(batch, "All 50 sheets at once"), (out, "One sheet at a time")]
):
    ax = axs[j]
    data = pd.read_csv(where / "sheets.csv")
    matrix = []
    for key in names:
        for i in range(1, 7):
            s = data[(data.group == key) & (data.session == i)].sort_values("sheet")
            assert len(s) == 50
            matrix.append(
                [
                    (
                        0
                        if t.status == "switch"
                        else (
                            3 if t.status == "reversal" else 1 if t.B_count == 20 else 2
                        )
                    )
                    for t in s.itertuples()
                ]
            )
    ax.imshow(
        matrix,
        aspect="auto",
        cmap=ListedColormap(colors),
        vmin=0,
        vmax=3,
        interpolation="none",
    )
    for pos in np.arange(0.5, 36, 1):
        ax.axhline(pos, color="white", lw=0.4)
    for pos in np.arange(5.5, 35, 6):
        ax.axhline(pos, color="white", lw=2.4)
    ax.set_xticks([0, 9, 19, 29, 39, 49], [1, 10, 20, 30, 40, 50])
    ax.set_yticks(np.arange(2.5, 36, 6), list(names.values()))
    ax.tick_params(length=0, labelsize=9, pad=4)
    ax.set_title(title, fontsize=11)
    ax.spines[:].set_visible(False)
f.legend(
    handles=[
        Patch(facecolor=c, label=name)
        for c, name in zip(
            colors, ["Interior switch", "All sure", "All lottery", "Reversal"]
        )
    ],
    ncol=4,
    loc="lower center",
    frameon=False,
    fontsize=9,
)
f.subplots_adjust(bottom=0.15, top=0.92, left=0.11, right=0.99, wspace=0.045)
f.savefig(
    out / "patterns.pdf",
    bbox_inches="tight",
    metadata={"CreationDate": None},
    pad_inches=0.03,
)
f.savefig(out / "patterns.png", bbox_inches="tight", dpi=200, pad_inches=0.03)

# Coefficient views. Do not draw or connect omitted domains.
f, axes = plt.subplots(
    2, 2, figsize=(7.15, 5.7), gridspec_kw={"height_ratios": [2.25, 1]}, sharex="col"
)
styles = {
    "CPT": ("#182534", "-", 1.8),
    "EUT": ("#182534", "--", 1.2),
    "a": ("#047f71", "-", 1.45),
    "d": ("#bc3952", "-", 1.5),
    "b": ("#395bae", "-", 1.5),
    "c": ("#c25114", "-", 1.5),
    "x": ("#914497", "--", 1.3),
    "reference": ("#826016", "-.", 1.25),
    "EV-B": ("#545c68", ":", 1.55),
}
labs = {**names, "CPT": "Zurich CPT", "EUT": "Zurich EUT", "EV-B": "EV, sure at ties"}
x = np.linspace(0, 1, 2001)
handles = {}
for j, dom in enumerate("GL"):
    top, bot = axes[:, j]
    top.plot(x, x, color=".68", lw=0.8)
    bot.axhline(0, color=".6", lw=0.7)
    for k, (color, ls, width) in styles.items():
        g, t = both.loc[k, ["gamma" + dom, "delta" + dom]]
        if not (np.isfinite(g) and np.isfinite(t)):
            continue
        y = t * x**g / (t * x**g + (1 - x) ** g)
        if k != "EV-B":
            top.plot(x, y, c=color, ls=ls, lw=width)
        if k not in people.index:
            bot.plot(x, 100 * (y - x), c=color, ls=ls, lw=width)
        handles[k] = plt.Line2D([], [], color=color, lw=width, ls=ls, label=labs[k])
    top.set_title(["Gains", "Losses"][j], fontsize=12)
    top.set(ylim=(0, 1), xlim=(0, 1))
    bot.set_xlabel("Probability of the extreme outcome")
    for ax in [top, bot]:
        ax.grid(color=".92", lw=0.5)
        ax.set_axisbelow(True)
        ax.tick_params(labelsize=9)
axes[0, 0].set_ylabel("Decision weight")
axes[1, 0].set_ylabel("Deviation (pp)")
lo, hi = np.array([a.get_ylim() for a in axes[1]]).T
for a in axes[1]:
    a.set_ylim(min(lo), max(hi))
f.legend(
    handles=list(handles.values()),
    ncol=4,
    loc="lower center",
    frameon=False,
    fontsize=9,
)
f.subplots_adjust(
    left=0.085, bottom=0.19, right=0.984, top=0.945, wspace=0.22, hspace=0.12
)
f.savefig(
    out / "weights.pdf",
    bbox_inches="tight",
    metadata={"CreationDate": None},
    pad_inches=0.03,
)
f.savefig(out / "weights.png", bbox_inches="tight", dpi=200, pad_inches=0.03)
slopes = pd.read_csv(out / "response_slopes.csv")


def subset(g, wave):
    return slopes[(slopes.group == g) & (slopes.wave == wave)]


save(
    "response",
    [
        [names[g]]
        + [fmt(subset(g, w).slope.mean()) for w in ("batch", "single")]
        + [fmt(subset(g, "single").slope.min()), fmt(subset(g, "single").slope.max())]
        + [fmt(subset(g, w).commonest.mean(), 1) for w in ("batch", "single")]
        for g in names
    ],
)

# The worked example is lottery G23 (95% chance of 20 and 5% chance of zero).
sheets = pd.read_csv(out / "sheets.csv")
g23 = sheets.query("id=='G23'").set_index(["group", "session"]).sort_index()
assert len(g23) == 36
menu = pd.read_csv(batch / "menu.csv").query("id=='G23'")
assert np.allclose(menu.EV, 19) and np.allclose(menu.price, np.arange(20, 0, -1))
example = []
for key, label in names.items():
    t = g23.loc[key]
    example.append([label, *list(t.B_count), *(v[2] for v in t.choices)])
for key in ["EUT", "CPT"]:
    gap = menu[key + "_gap"]
    count = (gap < 0).sum()
    example.append(
        [f"Zurich {key}", *([count] * 6), *(["A" if gap.iloc[2] > 0 else "B"] * 6)]
    )
save("example", example)
