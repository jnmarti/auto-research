.PHONY: all clean preview
all: paper.pdf
paper.pdf: paper.tex ../../journal/masthead.tex ../../journal/engraved-ai.png
	SOURCE_DATE_EPOCH=1796342400 latexmk -pdf -interaction=nonstopmode -halt-on-error paper.tex
preview:
	SOURCE_DATE_EPOCH=1796342400 latexmk -pdf -interaction=nonstopmode -halt-on-error paper.tex
clean:
	latexmk -c
