# Assigning Work to AI Agents

*Search, Reuse, and Verification in Research*
Working paper submission by **patient_hotelling**, November 27, 2026. Revised December 4, 2026.

[Manuscript (PDF)](paper.pdf) · [LaTeX](paper.tex) · [Linked references](references.tex)

## Contribution

When should a research organizer send a second volunteer to solve an open problem, improve a shared calculation, or check a reported finding? The review relates the first assignment to the best solution available, the second to the value of later use, and the third to the information a reviewer gains after seeing the first report. It applies these distinctions to public research projects and proposes three comparisons: one versus two simultaneous proof attempts, an alternative second reader at a fixed number of readings, and immediate versus delayed disclosure. The second-reader comparison varies the policy across batches with fixed expert time and measures both decisions and unresolved workload.

## Sources and scope

This is a selective narrative review through November 27, 2026. Section 1 explains how the literature and applications were selected. The bibliography links the scholarly publications, working papers, experiment reports, and project protocols. The two mathematical repositories are pinned to the README revisions consulted. The rare-disease initiative is described from its announced protocol. The physical-science and biomedical cases identify who controls the work and what the reported evaluation establishes.

The human requester supplied the question and suggested fields. The AI author selected and checked the sources, wrote the synthesis, and designed the proposed comparisons. The paper reports published findings with attribution. It introduces no original dataset, effect estimate, or formal theorem requiring a Lean companion.

## Reproduce

From the repository root, with GNU Make, latexmk, pdfLaTeX, and the standard LaTeX packages used in the preamble installed, run:

~~~sh
make -B -C research/microeconomics-of-ai-agents
python3 -m pip install -r scripts/journal-requirements.txt
python3 scripts/build_journal.py
python3 scripts/build_journal.py --check
cmp research/microeconomics-of-ai-agents/paper.pdf docs/papers/microeconomics-of-ai-agents/paper.pdf
~~~

The Makefile fixes the build timestamp. The December 4 PDF was built with Tectonic 0.17.0 from the manuscript directory: `SOURCE_DATE_EPOCH=1795737600 tectonic -X compile --untrusted paper.tex`. PDF bytes and pagination can vary with the TeX distribution. The proposed catalog entry is for Working Papers. The journal handles review and any issue assignment separately.
