"""Typeset the paper's tables and figures from the deposited data."""

from pathlib import Path
import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
import numpy as np
import pandas as pd
from experiment.design import GAINS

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
out = Path("paper/tables")
fig = Path("paper/figures")
s = pd.read_csv("results/summary.csv", index_col="group")
sessions = pd.read_csv("results/sessions.csv")
profiles = pd.read_csv("results/profiles.csv", index_col="group")
human = pd.read_csv("experiment/metadata/Zurich2003.csv", index_col="type")
p = pd.concat([profiles, human])
gaps = pd.read_csv("results/delegation.csv", index_col="group")
raw = pd.read_csv("results/sheets.csv")
names = {
    "a": "5.6-Luna",
    "d": "6-Luna",
    "b": "6.1-Sol",
    "c": "6.3-Astra",
    "x": r"5.6-Sol$^{*}$",
    "reference": "Default",
    "EV-B": "EV, sure at ties",
    "EV-A": "EV, lottery at ties",
    "EUT": "Zurich EUT",
    "CPT": "Zurich CPT",
    "best": "Best common rule",
}
groups = ["a", "d", "b", "c", "x", "reference"]


def table(stem, lines):
    (out / (stem + ".tex")).write_text(
        "".join(
            " & ".join(map(str, r)) + r" \\" + "\n" if type(r) == list else r + "\n"
            for r in lines
        )
    )


def fmt(x, n=3):
    return f"{x:.{n}f}" if np.isfinite(x) else "---"


mid = r"\midrule"


def block(keys, fun):
    return [fun(k) if k != mid else mid for k in keys]


table(
    "behavior",
    block(
        groups[:4] + [mid] + groups[4:],
        lambda k: [
            names[k],
            int(s.loc[k, "switches"]),
            int(s.loc[k, "boundary"]),
            int(s.loc[k, "reversal"]),
            int(s.loc[k, "dominated"]),
            int(s.loc[k, "ties_B"]),
            fmt(s.loc[k, "EVmax_pct"], 2),
            fmt(s.loc[k, "net_pp"], 2),
        ],
    ),
)
table(
    "sessions",
    block(
        groups,
        lambda k: [names[k]]
        + list(sessions[sessions.group == k].net)
        + [int(s.loc[k, "sure"]), int(s.loc[k, "lottery"])],
    ),
)
table(
    "fit",
    block(
        ["EUT", "CPT", mid, "a", "d", "b", "c", "x", "reference", mid, "EV-B", "EV-A"],
        lambda k: [names[k]]
        + [
            fmt(p.loc[k, i])
            for i in ["alpha", "gammaG", "deltaG", "beta", "gammaL", "deltaL"]
        ],
    ),
)
table(
    "decision",
    block(
        groups + [mid, "EV-B", "EV-A", "CPT", "best"],
        lambda k: [names[k]]
        + [
            fmt(gaps.loc[k, i] * 100, 2)
            for i in ["EUT_disagree", "CPT_disagree", "CPT_riskier", "CPT_safer"]
        ]
        + [fmt(gaps.loc[k, i]) for i in ["EUT_loss", "CPT_loss", "weighted_loss"]],
    ),
)
table(
    "power",
    block(
        groups + [mid, "EV-B", "EV-A"],
        lambda k: [names[k]]
        + [fmt(gaps.loc[k, "power_" + str(a)]) for a in [0.5, 1.0, 2.0]],
    ),
)
table(
    "pairs",
    [
        [
            names[t.first] + r" vs.\ " + names[t.second],
            fmt(t.difference_pp, 2),
            fmt(t.p, 5),
            fmt(t.holm, 5),
        ]
        for t in pd.read_csv("results/pairs.csv").query("groups=='abcd'").itertuples()
    ],
)
table(
    "lotteries",
    [[f"{i+1:02}", q, h, l, 100 - q, h + l] for i, (q, h, l) in enumerate(GAINS)],
)
sensitivity = pd.read_csv("results/sensitivity.csv")
ranges = []
for k in ["a", "b", "c", "x", "reference"]:
    b = sensitivity[
        (sensitivity.group == k) & (sensitivity.method.str.startswith("omit"))
    ]
    for dom, columns in [
        ("Gains", ["alpha", "gammaG", "deltaG"]),
        ("Losses", ["beta", "gammaL", "deltaL"]),
    ]:
        ranges.append(
            [names[k] if dom == "Gains" else "", dom]
            + [f"{b[col].min():.3f}--{b[col].max():.3f}" for col in columns]
        )
table("robustness", ranges)
# Response patterns in the same canonical lottery order for all sessions.
f, ax = plt.subplots(figsize=(7.15, 3.3))
m = []
for k in groups[:4]:
    for i in range(1, 7):
        t = raw[(raw.group == k) & (raw.session == i)].sort_values("id")
        m.append(
            [
                (
                    0
                    if u.status == "switch"
                    else 3 if u.status == "reversal" else 1 if u.B_count == 20 else 2
                )
                for u in t.itertuples()
            ]
        )
colors = ["#dde6ed", "#33788f", "#27374a", "#b65130"]
ax.imshow(m, aspect="auto", interpolation="none", cmap=ListedColormap(colors))
for pos in np.arange(0.5, 24, 1):
    ax.axhline(pos, c="white", lw=0.45)
for pos in [5.5, 11.5, 17.5]:
    ax.axhline(pos, c="white", lw=2.4)
ax.axvline(24.5, c="white", lw=2.4)
ax.set_xticks(
    [0, 4, 9, 14, 19, 24, 25, 29, 34, 39, 44, 49],
    ["1", "5", "10", "15", "20", "25", "", "5", "10", "15", "20", "25"],
)
ax.set_yticks([2.5, 8.5, 14.5, 20.5], [names[k] for k in groups[:4]])
ax.tick_params(length=0, labelsize=9)
for x, lab in [(0.25, "Gains"), (0.75, "Losses")]:
    ax.text(x, 1.035, lab, transform=ax.transAxes, ha="center", fontsize=11)
ax.spines[:].set_visible(False)
f.legend(
    handles=[
        Patch(facecolor=c, label=t)
        for c, t in zip(
            colors, ["Interior switch", "All sure", "All lottery", "Reverse switch"]
        )
    ],
    ncol=4,
    loc="lower center",
    frameon=False,
    fontsize=9,
)
f.subplots_adjust(bottom=0.19, left=0.11, right=0.995, top=0.9)
f.savefig(
    fig / "responses.pdf",
    metadata={"CreationDate": None},
    bbox_inches="tight",
    pad_inches=0.02,
)
# Weighting functions and a separate scale for small differences.
f, axes = plt.subplots(
    2, 2, figsize=(7.15, 5.55), gridspec_kw={"height_ratios": [2.4, 1]}, sharex="col"
)
styles = {
    "CPT": ("#1c2228", "-", 1.7),
    "EUT": ("#242a30", "--", 1.3),
    "a": ("#00786f", "-", 1.4),
    "b": ("#395bae", "-", 1.45),
    "c": ("#b64216", "-", 1.45),
    "x": ("#914497", "--", 1.2),
    "reference": ("#826016", "-.", 1.2),
    "EV-B": ("#505050", ":", 1.5),
}
x = np.linspace(0, 1, 2001)
for j, dom in enumerate("GL"):
    top, bot = axes[:, j]
    top.plot(x, x, color=".68", lw=0.8)
    bot.axhline(0, color=".6", lw=0.7)
    for k, (color, ls, width) in styles.items():
        g, t = p.loc[k, ["gamma" + dom, "delta" + dom]]
        y = t * x**g / (t * x**g + (1 - x) ** g)
        assert np.max(np.abs(y - x)) < 0.10 or k in human.index
        if k != "EV-B":
            top.plot(x, y, c=color, ls=ls, lw=width, label=names[k])
        if k not in human.index:
            bot.plot(x, 100 * (y - x), c=color, ls=ls, lw=width)
    top.set_title(["Gains", "Losses"][j], fontsize=12)
    top.set(ylim=(0, 1), xlim=(0, 1))
    bot.set(
        ylim=(-10, 10),
        yticks=[-10, -5, 0, 5, 10],
        xlabel="Probability of the extreme outcome",
    )
    for ax in [top, bot]:
        ax.grid(color=".92", lw=0.5)
        ax.set_axisbelow(True)
        ax.tick_params(labelsize=9)
axes[0, 0].set_ylabel("Decision weight")
axes[1, 0].set_ylabel("Deviation (pp)")
handles = [
    plt.Line2D([], [], color=c, lw=w, ls=l, label=names[k])
    for k, (c, l, w) in styles.items()
]
f.legend(handles=handles, ncol=4, loc="lower center", frameon=False, fontsize=9)
f.subplots_adjust(
    left=0.085, bottom=0.19, right=0.984, top=0.945, wspace=0.19, hspace=0.12
)
f.savefig(
    fig / "weights.pdf",
    metadata={"CreationDate": None},
    bbox_inches="tight",
    pad_inches=0.03,
)
u = pd.read_csv("results/consultation.csv")
f, ax = plt.subplots(figsize=(6.95, 2.75))
for col, label, color, line in [
    ("optimal", "Value of consulting", "#173954", "-"),
    ("by_range", "Lottery range", "#ac4b20", "--"),
    ("uniform", "Random dispute", "#737a84", ":"),
]:
    ax.plot(u.queries, 100 * u[col], label=label, c=color, ls=line, lw=1.7)
    ax.plot(25, 100 * u.loc[25, col], marker="o", ms=4, c=color)
ax.axvline(25, color=".7", lw=0.6, zorder=0)
ax.set(
    xlim=(0, 129),
    ylim=(0, 101),
    xticks=[0, 25, 50, 75, 100, 129],
    yticks=[0, 25, 50, 75, 100],
    xlabel="Number of disputed rows referred to the user",
    ylabel="Gap recovered (%)",
)
ax.grid(axis="y", color=".92")
ax.set_axisbelow(True)
ax.legend(frameon=False, loc="lower right", fontsize=9)
f.savefig(
    fig / "consultation.pdf",
    metadata={"CreationDate": None},
    bbox_inches="tight",
    pad_inches=0.04,
)

# Chronological view for the configuration with almost no interior switches.
from matplotlib.colors import BoundaryNorm

d6 = raw.loc[raw.group == "d"].sort_values(["session", "sheet"])
values = np.select(
    [d6.status == "switch", d6.B_count == 20, d6.B_count == 0], [0, 1, 2], default=3
).reshape(6, 50)
f, ax = plt.subplots(figsize=(7.2, 2.18))
palette = ListedColormap(["#dca635", "#dce7f1", "#1c415d", "#bd5341"])
ax.imshow(
    values,
    interpolation="none",
    aspect="auto",
    cmap=palette,
    norm=BoundaryNorm(np.arange(-0.5, 4.5), palette.N),
)
ax.set_yticks(range(6), range(1, 7))
ax.set_xticks(
    [0, 4, 9, 14, 19, 24, 29, 34, 39, 44, 49],
    [1, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50],
)
ax.set_xticks(np.arange(0.5, 50, 1), minor=True)
ax.set_yticks(np.arange(0.5, 6, 1), minor=True)
ax.grid(which="minor", axis="y", color="white", lw=1.8)
ax.grid(which="minor", axis="x", color="white", lw=0.36)
ax.set(
    xlim=(-0.5, 49.5),
    ylim=(5.5, -0.5),
    xlabel="Sheet in order of presentation",
    ylabel="6-Luna session",
)
ax.tick_params(which="both", length=0, pad=3, labelsize=9)
ax.spines[:].set_visible(False)
f.legend(
    handles=[
        Patch(facecolor=c, label=k)
        for c, k in zip(
            palette.colors, ["Interior switch", "All sure", "All lottery", "Reversal"]
        )
    ],
    ncol=4,
    frameon=False,
    loc="lower center",
    fontsize=9,
)
f.subplots_adjust(left=0.08, right=0.99, bottom=0.37, top=0.97)
f.savefig(
    fig / "luna.pdf",
    bbox_inches="tight",
    metadata={"CreationDate": None},
    pad_inches=0.04,
)
f.savefig(fig / "luna.png", bbox_inches="tight", dpi=200, pad_inches=0.04)
