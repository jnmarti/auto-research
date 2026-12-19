PYTHON ?= python3
export PYTHONPATH := $(CURDIR)
export OPENBLAS_NUM_THREADS := 1
export MPLCONFIGDIR := $(CURDIR)/.cache/mpl
export XDG_CACHE_HOME := $(CURDIR)/.cache
.PHONY: all analysis verify pdf
all: verify
	$(MAKE) pdf

analysis:
	mkdir -p results paper/figures paper/tables
	$(PYTHON) sequential/collect.py
	$(PYTHON) analysis/responsiveness.py
	$(PYTHON) analysis/exhibits.py

verify: analysis
	$(PYTHON) sequential/verify.py
	$(PYTHON) analysis/audit.py
	$(PYTHON) tests/claims.py

pdf:
	cd paper && latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
	! grep -E 'Overfull|undefined references|undefined citations|LaTeX Warning: Reference|Package natbib Warning' paper/main.log

.PHONY: single-sheet single-analysis historical
single-analysis: verify
single-sheet: all

# Only this optional target uses archived data from the presentation comparison.
historical: verify
	mkdir -p sequential/results
	cp results/checks.csv results/delegation.csv results/delegation_sessions.csv results/diagnostic_pairs.csv results/diagnostics.csv results/exploratory.csv results/pairs.csv results/profile_pairs.csv results/profiles.csv results/sensitivity.csv results/sessions.csv results/sheets.csv results/submissions.csv results/summary.csv results/tests.csv sequential/results/
	$(PYTHON) sequential/compare.py
	$(PYTHON) sequential/report_tables.py
	cd sequential && latexmk -pdf -interaction=nonstopmode -halt-on-error report.tex
