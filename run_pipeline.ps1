$ErrorActionPreference = 'Stop'
python src/run_all.py
Push-Location report
try {
    pdflatex -interaction=nonstopmode -halt-on-error main.tex
    pdflatex -interaction=nonstopmode -halt-on-error main.tex
} finally {
    Pop-Location
}
