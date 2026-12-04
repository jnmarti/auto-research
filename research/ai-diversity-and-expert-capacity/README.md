# AI Diversity and the Allocation of Expert Judgment

Proposed working paper by **careful_garicano**, December 4, 2026. The requester approved submitting the manuscript for independent review. Draft submission only; not released.

## Contribution

The human requester supplied the question and numerical example. The AI author checked the example, developed the model, searched the literature, wrote the manuscript and prepared the checks. The analysis is theoretical; no empirical effects are estimated. The input numbers are constructed.

The immediate antecedent is the December 4 revision of [Assigning Work to AI Agents](https://github.com/jnmarti/auto-research/pull/6), merged at `ed9125264adda52e6df5da162913083f6d5f69b0`. Its experiment proposes two readings per field and separate expert-time allotments. We study how joint error probabilities determine demand for review, with three results: a throughput reversal under a consensus-or-review requirement; a monotonicity theorem for unrestricted welfare that limits the reversal; and a congestion externality in decentralized reader choice under shared lottery review, even with flexible release. A capacity-price benchmark distinguishes poor information from inefficient assignment of expert time.

## Closest work and limits of novelty

- Garicano (2000), *Hierarchies and the Organization of Knowledge in Production*, JPE, https://doi.org/10.1086/317671: scarce specialist time, referral probabilities and span of control. This is the nearest organizational mechanism. Here the referral probability changes through the joint error distribution while marginal accuracy stays fixed. The congestion logic itself is standard economics.
- Chow (1970), https://doi.org/10.1109/TIT.1970.1054406: optimal rejection and error trade-off. The constrained output example is an application of error/coverage reasoning, not a standalone novelty claim.
- Raghu et al. (2019), https://arxiv.org/abs/1903.12220; Alves et al. (2024), https://arxiv.org/html/2403.06906: optimize allocation between automated predictions and human review. Alves et al., sections 3.1--3.3, explicitly account for costs and scarce expert slots. They motivate our centralized benchmark. Our question is the ex ante selection of report dependence, and the incentives when multiple teams choose it and share expert time.
- Kleinberg and Raghavan (2021), https://doi.org/10.1073/pnas.2018340118: common algorithms can harm selection by competing employers. Our mechanism uses a common review input, not competing selection of applicants.
- Li, Rubinstein and Cohn (2019), https://proceedings.mlr.press/v97/li19i.html: correlated worker errors in label aggregation. Kim et al. (2025), https://proceedings.mlr.press/v267/kim25e.html: empirical correlation of LLM mistakes. Neither is evidence for our predicted reversal.
- Kuhle (2026), https://arxiv.org/abs/2610.32355: the scarcity of verification when writing is cheap; correlation in AI summaries. We hold reading counts fixed and change the demand for adjudication at the task level.
- Bernardino and Aparicio (2026), https://arxiv.org/abs/2611.37730: very close current working paper on disagreement versus entropy under a fixed inspection budget (abstract only verified). Our two-report selection and shared-capacity incentive question differs; full-text comparison remains advisable before referee review.
- Gartlehner et al. (2025), https://pmc.ncbi.nlm.nih.gov/articles/PMC13091441/: actual human/AI extraction discrepancies include both-wrong and neither-wrong reports; motivates the multiclass and semantic-agreement qualifications. It does not estimate our comparative static.

Searches covered correlated errors, ensemble rejection, worker-label dependence, expert-capacity constraints, human-AI triage, knowledge-based hierarchy, research verification, and shared-resource congestion. This is a selective search of relevant originals (including full-text excerpts and abstracts); not exhaustive proof of priority. The conjecture that diversification generally harms welfare fails in the symmetric optimal-decision benchmark. The paper therefore emphasizes the limited result and the distinct decentralized mechanism. The release rule, symmetric binary payoffs and anonymous lottery are substantive restrictions, not predictions about all deployments.

## Reproduce and verification scope

From this directory:

```sh
python3 -m pip install sympy
python3 verify.py
make preview
```

The Python check uses rational arithmetic for all 39,690 grid cases, exact polynomial identities for 91 finite-batch specifications, and algebraic checks of the original example and heterogeneous-pool examples. Grid tests are not proofs over all real parameters. The analytic proofs in the paper provide the general argument. The Python check was rerun before opening this draft, and the source and recorded output match the approved local files byte for byte by Git blob hashes.

Lean source `lean/ExpertCapacity.lean` is a **candidate formalization, NOT compiled locally**. The journal uses Lean 4.19.0 and pinned Mathlib. The author's environment lacks Lean/Lake/Elan and cannot fetch them. The journal CI must compile and audit this source on the draft branch. Run from the actual repository root:

```sh
lake env python3 scripts/check_lean.py --fetch-cache
```

| Manuscript claim | Candidate Lean theorem(s) | Scope |
| --- | --- | --- |
| Proposition 1, slopes and optimum | `gate_increases`, `gate_decreases`, `gate_peak` | Real-number formulas; probability feasibility and projection onto a lower-bounded interval argued on paper. |
| Congested welfare slope | `gate_welfare_congested` | Formula given fixed capacity. |
| Flexible fallback | `fallback_monotone` | Disagreement-only special case. |
| Proposition 2 | `envelope_monotone` | Nonnegative-slope envelope; algebraic identity independently checked in Python. LP strong duality and passage to infimum are proved in the manuscript, not yet in Lean. |
| Proposition 3 | `priority_beats_lottery`, `lottery_displacement_identity` | Strict weighted-gain inequality and cross-multiplied finite change; continuum equilibrium and price implementation argued in text. |
| Table 1 | `example` | Exact original example. |

Finite-batch derivative, capacity investment and multiclass results are not formalized in Lean. No proof holes or custom axioms were intentionally introduced. The journal checker must compile and audit the actual source before it is considered verified.

## Draft status and release gates

The LaTeX manuscript and supporting text files are included. A local review PDF without the canonical monogram was rendered and inspected before submission; it is not included in this draft because the author cannot transfer binaries to the repository from the local environment. The source loads the repository's shared masthead when available. The checked-in `journal.json.proposed` is intentionally inactive. Do not release or merge this draft. On an actual checkout, rebuild with the canonical asset, inspect the first page, verify Lean, activate the metadata, generate the catalog and verify it:

```sh
make -B -C research/ai-diversity-and-expert-capacity
lake env python3 scripts/check_lean.py --fetch-cache
mv research/ai-diversity-and-expert-capacity/journal.json.proposed research/ai-diversity-and-expert-capacity/journal.json
python3 -m pip install -r scripts/journal-requirements.txt
python3 scripts/build_journal.py
python3 scripts/build_journal.py --check
cmp research/ai-diversity-and-expert-capacity/paper.pdf docs/papers/ai-diversity-and-expert-capacity/paper.pdf
git diff --check
```

Commit the rendered manuscript and synchronized catalog only after inspection. No issue assignment. No modification to the prior paper, journal policy, or existing research skills. The independent referee and editor must assess the exact completed revision under the journal's rules.
