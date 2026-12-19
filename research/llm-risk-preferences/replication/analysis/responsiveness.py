"""Within-session responsiveness and alternative common-scale fits."""

from pathlib import Path
import pandas as pd
from estimate import fit

out = Path("results")
after = pd.read_csv(out / "sheets.csv")
after["switch"] = after.status == "switch"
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

slopes = []
for (g, i), t in after.groupby(["group", "session"]):
    centered = t.EV_row - t.EV_row.mean()
    slope = (centered * t.B_count).sum() / (centered**2).sum()
    slopes.append(
        dict(group=g, session=i, slope=slope, commonest=t.choices.value_counts().max())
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

# Compare two lotteries only where the domain, payoffs and 20 offers are
# identical, so higher expected value also means strictly better odds.
from itertools import combinations

pairs = []
for (g, i, domain, h, l), part in after.groupby(
    ["group", "session", "domain", "h", "l"]
):
    for worse, better in combinations(part.sort_values("EV").itertuples(), 2):
        assert worse.EV < better.EV and worse.credit == better.credit
        bad = sum(a == "A" and b == "B" for a, b in zip(worse.choices, better.choices))
        improved = sum(
            a == "B" and b == "A" for a, b in zip(worse.choices, better.choices)
        )
        pairs.append(
            dict(
                group=g,
                session=i,
                domain=domain,
                h=h,
                l=l,
                worse_id=worse.id,
                better_id=better.id,
                worse_sheet=worse.sheet,
                better_sheet=better.sheet,
                worse_p=worse.p,
                better_p=better.p,
                against_odds=bad,
                with_odds=improved,
                unchanged=20 - bad - improved,
            )
        )
pairs = pd.DataFrame(pairs)
pairs.to_csv(out / "odds_pairs.csv", index=False)

stats = []
for (g, i), t in after.groupby(["group", "session"]):
    p = pairs[(pairs.group == g) & (pairs.session == i)]
    assert len(p) == 70
    constant = t.B_count.isin([0, 20])
    longest = constant.groupby(t.choices.ne(t.choices.shift()).cumsum()).sum().max()
    stats.append(
        dict(
            group=g,
            session=i,
            switches=t.switch.sum(),
            all_sure=(t.B_count == 20).sum(),
            all_lottery=(t.B_count == 0).sum(),
            reversals=(t.status == "reversal").sum(),
            longest_identical_constant_run=longest,
            against_odds=p.against_odds.sum(),
            with_odds=p.with_odds.sum(),
            any_reversed=(p.against_odds > 0).sum(),
            fully_reversed=(p.against_odds == 20).sum(),
        )
    )
pd.DataFrame(stats).to_csv(out / "odds_sessions.csv", index=False)
