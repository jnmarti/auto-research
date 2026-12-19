# Whose Risk Does an AI Agent Take?

**Default Choices and the Value of Knowing the User**

Juan Nelson Martínez Dahbura · Working paper

[Read the paper](paper/main.pdf) · [LaTeX source](paper/main.tex) · [Protocol](sequential/README.md) · [Recorded answers](sequential/raw) · [Model settings](sequential/settings.json) · [Results](results/summary.csv)

A client can take CHF 18 or a 95% chance of CHF 20 and otherwise zero. In six sessions each, 6.1-Sol always chose the cash and 6.3-Astra always chose the gamble. The two human profiles estimated by [Bruhin, Fehr-Duda and Epper (2010)](https://doi.org/10.3982/ECTA7139) also disagree about which option to take.

The paper uses **only the single-sheet experiment**. Each of 36 fresh agent sessions received one lottery at a time and submitted all 20 decisions on that sheet before seeing the next lottery. Each session completed 50 main sheets in a continuing conversation. The 36,000 decisions are clustered in 36 sessions. The agents faced hypothetical payoffs and received no client's instructions. Comparisons with human preferences use predictions from the published Zurich 2003 profiles. No human microdata enter the study.

## Configurations

| File prefix | Requested configuration | Sessions | Interior switches out of 300 |
| --- | --- | ---: | ---: |
| a | gpt-5.6-luna | 6 | 278 |
| d | gpt-6-luna | 6 | 5 |
| b | gpt-6.1-sol | 6 | 288 |
| c | gpt-6.3-astra | 6 | 252 |
| x | gpt-5.6-sol, unverified request | 6 | 243 |
| p | Inherited default, exact model unknown | 6 | 252 |

The four catalogued configurations form the main comparison. The last two are supplementary. All decisions enter the client comparisons. Estimation of certainty equivalents uses interior switches only. The five 6-Luna switches are insufficient to fit the model. Model labels bundle inference settings and service conditions. The comparisons do not identify a causal effect of capability.

## Reproduce the paper

Use Python 3.12, GNU Make, pdfLaTeX and latexmk with the recommended and extra LaTeX packages and recommended fonts. Figures use Liberation Serif with DejaVu Serif as fallback. Run from the repository root.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
make all
```

The offline build validates every submission, regenerates the analysis, checks the manuscript claims and compiles [paper/main.pdf](paper/main.pdf). Run `make verify` for the analysis and tests or `make pdf` to compile the committed exhibits alone. The build requires no model calls, keys or downloads. See the [protocol](sequential/README.md) for live collection details.

## Replication files

| Files | Use |
| --- | --- |
| [Design](experiment/design.py), [forms](experiment/forms), [human parameters](experiment/metadata/Zurich2003.csv) | Recover the menu, matched income distributions and published benchmarks |
| [Tasks](sequential/tasks.jsonl), [instructions](sequential/operations.txt), [program](sequential/serve.py), [logs](sequential/logs), [draws](sequential/draws.csv) | Inspect the prompts, order of presentation, submitted answers and hypothetical payments |
| [Sheets](results/sheets.csv), [sessions](results/sessions.csv), [patterns](results/patterns.csv), [responsiveness](results/response_slopes.csv) | Trace each string to its switch, reversals, dominated actions and departures from expected value |
| [6-Luna sequence](paper/figures/luna.png), [matched lotteries](results/odds_pairs.csv), [session checks](results/odds_sessions.csv) | Compare responses as odds improve for the same prizes and sure offers (Appendix D) |
| [Likelihood](analysis/estimate.py), [profiles](results/profiles.csv), [sensitivity](results/sensitivity.csv), [common scale](results/common_scale.csv) | Compare conditional fits, human distances, deterministic rules and alternative noise assumptions |
| [Tests](results/tests.csv), [pairs](results/pairs.csv), [coefficient tests](results/profile_pairs.csv), [diagnostics](results/diagnostics.csv) | Compare whole sessions within matched orders. The main family is abcd. Missing tests are blank |
| [Client scores](results/delegation.csv), [matched comparisons](results/gap_pairs.csv), [subsets](results/gap_samples.csv), [consultation](results/consultation.csv) | Evaluate the choices against alternative preferences and check sensitivity to stakes and ties |
| [Verification](sequential/verify.py), [audit](analysis/audit.py), [claims](tests/claims.py) | Check the letters against the numeric schedule, replay draws, test optimizer recovery and verify reported results |

The study used ChatGPT and Codex in experimental administration, programming, analysis and drafting.
