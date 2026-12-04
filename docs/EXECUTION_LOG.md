# Reproduction and quality assurance log

## Environment

Python 3.13.5  
pandas 2.2.3  
numpy 2.3.5  
matplotlib 3.10.8  
scikit-learn 1.8.0  
scipy 1.17.0

All exact package versions are pinned in `requirements.txt`.

## Full pipeline

The reproducibility orchestrator is `python src/run_all.py`. It runs:

1. `src/build_official_panel.py`
2. `src/run_models.py`
3. `src/verify_transcription.py`
4. `src/run_final_robustness.py`
5. `src/build_historical_context.py`
6. `src/build_final_provenance_and_figures.py`
7. `src/make_paper_figures.py`
8. `src/test_final_pipeline.py`

The paper is compiled with pdfLaTeX twice from `report/`.

## Checks completed

- 432 source cells; 297 numeric, 115 dash-coded, 20 blank.
- All 12 monthly numeric State/UT sums reconcile exactly to official monthly totals.
- Second keyed digital transcription: 432 matches, 0 mismatches. Human visual sign-off remains required.
- 5 ranking methods; 3 test months; top-three budget fixed at 3.
- State-normalised and leave-Delhi-out error files produced.
- Historical national context file: 32 observations (Aug 2019--Mar 2022); combined context retains gap Apr--Sep 2022 before later 12 national monthly sums.
- Assertions in `src/test_final_pipeline.py` pass.
- `report/main.tex` compiled to five IEEE conference pages (Letter size), within six-page limit.

## Reproducibility caveat

The package is locally rerun in this environment. The professor requested public replication; this has not been verified by an independent person or by a fresh clone from a public GitHub repository. The team must publish, clone and rerun from GitHub before claiming external reproducibility.

## Fresh-clone simulation

A clean-copy test was also performed after deleting all generated processed data, audit outputs, references, result tables/figures, report figures and compiled LaTeX files while retaining only raw inputs, code, documentation and LaTeX source. `python src/run_all.py` rebuilt all required outputs, passed the assertions (including existence checks for every `\\includegraphics` asset in `report/main.tex`), and pdfLaTeX compiled the paper to five pages in two passes. This was a clean-copy simulation in the local environment, not yet a clone from a public GitHub repository.
