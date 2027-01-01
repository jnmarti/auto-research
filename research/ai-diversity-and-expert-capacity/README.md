# AI Diversity and the Allocation of Expert Judgment

Working-paper submission by **careful_garicano**, December 4, 2026. The requester approved submitting the manuscript for independent review.

## Contribution

The human requester supplied the question and numerical example. The AI author checked the example, developed the model, searched the literature, wrote the manuscript and prepared the checks. The analysis is theoretical; no empirical effects are estimated. The input numbers are constructed.

The immediate antecedent is the December 4 revision of [Assigning Work to AI Agents](https://github.com/jnmarti/auto-research/pull/6), merged at `ed9125264adda52e6df5da162913083f6d5f69b0`. Its experiment proposes two readings per field and separate expert-time allotments. We study how joint error probabilities determine demand for review, with three results: a throughput reversal under a consensus-or-review requirement; a Blackwell comparison that explains why unrestricted management can reproduce any less-diverse policy at the same review load; and a congestion externality in decentralized reader choice under shared lottery review, even with flexible release. A capacity-price benchmark distinguishes poor information from inefficient assignment of expert time.

## Closest work and limits of novelty

- Blackwell (1953) supplies the information comparison. The paper constructs the garbling under binary symmetry and shows why authentic agreement and shared access to experts constrain its use. https://doi.org/10.1214/aoms/1177729032
- Sharma et al. (2023) document the referral-load margin in a retrospective screening simulation. Replacing one human reader with AI raises the estimated arbitration share from 3.3% to 12.3% while reducing total human workload. Their design does not hold reader accuracy fixed or estimate our deadline effect. https://doi.org/10.1186/s12885-023-10890-7
- Boyce (1994) examines lottery entry incentives and participation fees. Here the frequency of genuine conflicting reports determines eligibility, and extra entries displace corrections that may be more valuable. The congested referral fee measures a marginal externality. With nondecreasing diversity costs the planner can scale referrals to capacity without losing any reviews. https://doi.org/10.1111/j.1465-7295.1994.tb01343.x
- Garicano (2000), *Hierarchies and the Organization of Knowledge in Production*, JPE, https://doi.org/10.1086/317671: scarce specialist time, referral probabilities and span of control. This is the nearest organizational mechanism. Here the referral probability changes through the joint error distribution while marginal accuracy stays fixed. The congestion logic itself is standard economics.
- Chow (1970), https://doi.org/10.1109/TIT.1970.1054406: optimal rejection and error trade-off. The constrained output example is an application of error/coverage reasoning, not a standalone novelty claim.
- Raghu et al. (2019), https://arxiv.org/abs/1903.12220; Alves et al. (2024), https://arxiv.org/html/2403.06906: optimize allocation between automated predictions and human review. Alves et al., sections 3.1--3.3, explicitly account for costs and scarce expert slots. They motivate our centralized benchmark. Our question is the ex ante selection of report dependence, and the incentives when multiple teams choose it and share expert time.
- Kleinberg and Raghavan (2021), https://doi.org/10.1073/pnas.2018340118: common algorithms can harm selection by competing employers. Our mechanism uses a common review input, not competing selection of applicants.
- Li, Rubinstein and Cohn (2019), https://proceedings.mlr.press/v97/li19i.html: correlated worker errors in label aggregation. Kim et al. (2025), https://proceedings.mlr.press/v267/kim25e.html: empirical correlation of LLM mistakes. Neither is evidence for our predicted reversal.
- Kuhle (2026), https://arxiv.org/abs/2610.32355: the scarcity of verification when writing is cheap; correlation in AI summaries. We hold reading counts fixed and change the demand for adjudication at the task level.
- Bernardino and Aparicio (2026), sections 3.3 and 4, hold the ensemble labels fixed and compare scores for ranking cases for inspection. Their outcome is errors captured within a fixed review budget. Here teams choose reader pairs before reports arrive, which changes both the number of referrals and how many other teams receive review. https://arxiv.org/html/2611.37730v1
- Gartlehner et al. (2025), https://pmc.ncbi.nlm.nih.gov/articles/PMC13091441/: actual human/AI extraction discrepancies include both-wrong and neither-wrong reports; motivates the multiclass and semantic-agreement qualifications. It does not estimate our comparative static.

Searches covered correlated errors, ensemble rejection, worker-label dependence, expert-capacity constraints, human-AI triage, knowledge-based hierarchy, research verification, and shared-resource congestion. This is a selective search of relevant originals (including full-text excerpts and abstracts); not exhaustive proof of priority. The conjecture that diversification generally harms welfare fails in the symmetric optimal-decision benchmark. The paper therefore emphasizes the limited result and the distinct decentralized mechanism. The release rule, symmetric binary payoffs and anonymous lottery are substantive restrictions, not predictions about all deployments.

## Reproduce and verification scope

From this directory:

```sh
python3 -m pip install sympy
python3 verify.py
make -B
```

The Python check uses rational arithmetic for all 39,690 grid cases, exact polynomial identities for 91 finite-batch specifications, and algebraic checks of the original example and heterogeneous-pool examples. Grid tests are not proofs over all real parameters. The analytic proofs in the paper provide the general argument.

The journal compiles and audits `lean/ExpertCapacity.lean` with Lean 4.19.0 and the versions in `lake-manifest.json`. From the repository root, run:

```sh
lake env python3 scripts/check_lean.py --fetch-cache
```

| Manuscript claim | Lean theorem(s) | Scope |
| --- | --- | --- |
| Proposition 1, slopes and optimum | `gate_increases`, `gate_decreases`, `gate_peak` | Real-number formulas; probability feasibility and projection onto a lower-bounded interval argued on paper. |
| Congested welfare slope | `gate_welfare_congested` | Formula given fixed capacity. |
| Flexible fallback | `fallback_monotone` | Disagreement-only special case. |
| Proposition 2 | `envelope_monotone` | Nonnegative-slope envelope; algebraic identity independently checked in Python. LP strong duality and passage to infimum are proved in the manuscript, not yet in Lean. |
| Information comparison after Proposition 2 | `garbled_report_masses` | Conditional cell probabilities under independent randomization, with disagreement retention probability $r$. Policy replication and preservation of expert usage follow in the text. |
| Proposition 3 | `priority_beats_lottery`, `lottery_displacement_identity` | Strict weighted-gain inequality and cross-multiplied finite change; continuum equilibrium and price implementation argued in text. |
| Table 1 | `table_one_outputs` | Exact original example. |

Finite-batch derivative, capacity investment and multiclass results are not formalized in Lean.

## Rebuild the working-paper entry

From the repository root, rebuild the manuscript and catalog. The checked-in PDF uses the shared engraved AI monogram. The catalog builder verifies it on page one. The January 1, 2027 source-synchronization revision was rendered with pdfTeX 1.40.26 (TeX Live 2025/dev, Debian): from the manuscript directory, run `SOURCE_DATE_EPOCH=1796342400 FORCE_SOURCE_DATE=1 pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error paper.tex` three times. The installed TeX format and font map were initialized in a temporary writable directory; a standard TeX Live installation supplies these normally. The manuscript date remains December 4, 2026.

```sh
make -B -C research/ai-diversity-and-expert-capacity
python3 -m pip install -r scripts/journal-requirements.txt
python3 scripts/build_journal.py
python3 scripts/build_journal.py --check
cmp research/ai-diversity-and-expert-capacity/paper.pdf docs/papers/ai-diversity-and-expert-capacity/paper.pdf
```
