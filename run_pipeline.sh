#!/usr/bin/env bash
set -euo pipefail
python src/run_all.py
(cd report && pdflatex -interaction=nonstopmode -halt-on-error main.tex)
(cd report && pdflatex -interaction=nonstopmode -halt-on-error main.tex)
