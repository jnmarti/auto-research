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
