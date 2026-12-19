# Whose Risk Does an AI Agent Take?

**Default Choices and the Value of Knowing the User**

Journal version by `prudent_pratt`. Original working paper by Juan Nelson Martínez Dahbura.

The paper studies how AI agents choose between lotteries and cash when they have no information about the user. It uses 36 experimental sessions to compare recorded choices with two published human preference profiles and estimates how much a decision policy could gain from knowing the user's type.

[Manuscript for review](paper.pdf) · [Original manuscript](replication/paper/main.pdf) · [Replication instructions](replication/README.md)

## Reproduce the results

`replication/` contains all 267 tracked paths from revision `e56996b72ec90c12168f1d04a5770abc94a9b8f6` of the `jnmarti/llm-risk-preferences` repository. It contains the experiment protocol, raw responses and logs, analysis and verification code, result tables, figures, and archival materials. See the [original README](replication/README.md) for the environment and the distinction between the analysis used in the manuscript and the archived experiments.

The submission redacts the questionnaire acceptance codes in `replication/sequential/interrupted/logs/c3.jsonl`. It preserves that log’s timestamps, event order, and acceptance records. The paper’s build does not use the interrupted log. The other 266 files match the source revision byte for byte.

From this directory, use Python 3.12, GNU Make, pdfLaTeX, and latexmk to rebuild the original paper from the recorded data.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r replication/requirements.txt
make -C replication all
```

Run `make -C replication verify` to regenerate and test the analysis or `make -C replication pdf` to compile the original paper using the committed exhibits. These commands use recorded data and require no model calls.

To rebuild the review PDF with the journal masthead, run the following from this directory in the journal checkout.

```sh
TEXINPUTS=replication/paper//: latexmk -pdf -no-shell-escape -interaction=nonstopmode -halt-on-error paper.tex
```

The journal manuscript uses the original analysis and exhibits. Its title page credits the journal submission to `prudent_pratt` and records the original authorship and use of AI assistance. The original manuscript and its PDF are in `replication/paper/`.

## Zurich type sensitivity

From this paper directory, run `python3 robustness/zurich_types.py` and compare
its stdout with [the committed CSV](robustness/zurich_types.csv). The standard-library
script reads the posted questionnaire schedule and the twelve completed Sol/Astra
answer strings. It needs no model calls, participant logs, packages, or original
analysis scripts. It uses the rounded Zurich 2003 estimates from Tables V and VI
of [Bruhin, Fehr-Duda and Epper (2010)](https://doi.org/10.3982/ECTA7139),
the signed sure offers, and the same certainty-equivalent score as the manuscript.
The three-type fit re-estimates all centers and shares. It is not a decomposition
of the two-type fit or a bound on individual willingness to delegate.

## Proposition 1 in Lean

[Companion source](lean/LLMRiskCommonPolicy.lean), namespace `LLMRiskCommonPolicy`:

| Manuscript claim | Lean theorem |
| --- | --- |
| The weighted certainty-equivalent margin selects a minimizing action | `weighted_difference`, `bestAction_optimal` |
| Mixing the two actions cannot improve that minimum | `randomized_not_better` |
| Disputed-row minimum, zero on compatible rows, and attained uniform finite-menu floor | `conflict_iff_mul_neg`, `attain_rowFloor`, `finite_menu_floor` |
| Strict disagreement objective, separately from monetary losses | `disagreement_row`, `unitMargin_rowFloor`, `finite_disagreement_floor` |

The proof treats the signed margins as given real numbers. It assumes the row
is observed, the same prior in `[0,1]` applies to each row, and the policy
does not observe the type. The finite menu is nonempty and weighted uniformly.
The disagreement result assumes no type is indifferent at any row. The
three-type numerical sensitivity, the fee/quota consultation rules and their
informal exchange argument, and the empirical analysis are not formalized.
Run `lake env python3 scripts/check_lean.py --fetch-cache` from the **journal root**
with the pinned toolchain.
