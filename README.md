# ONORC-PULSE: final-review research and reproducibility package

**Project:** ONORC-PULSE: An Explainable Machine Learning Early-Warning Framework for Forecasting Inter-State Ration Portability Activity in India  
**Team 29:** Kshitij Raj (B2026080), Preethi P H (B2026091), Rohith Reddy (B2026096)  
**Institution:** Goa Institute of Management, Big Data Analytics

## Project status and scope

This repository contains the empirical work built from the team's second-review submission and the professor's final-review feedback. It is a limited proof-of-concept, not an operational ONORC forecasting service. The State/UT model panel covers only 13 complete State/UT series and 12 monthly observations (October 2022--September 2023). It has a three-month holdout test. Results must be interpreted as exploratory.

The project does not infer unique migrants, unmet food need, food shortage, migration corridors, causal effects or procurement requirements from transaction counts. The watchlist methods are analytical decision-support comparisons only.

## Repository map

```text
ONORC-PULSE/
├── data/
│   ├── raw/          # source-transcribed table; raw cell statuses retained
│   ├── processed/    # long panel and 13-unit balanced modelling panel
│   ├── audit/        # second transcription, 432-cell comparison, provenance register
│   └── reference/    # separate national-only historical context series
├── docs/             # data audit, model card, final-review results, run log, AI disclosure
├── report/
│   ├── main.tex      # IEEE conference LaTeX source
│   ├── main.pdf      # compiled paper (rebuild after final URL insertion)
│   └── figures/      # figures referenced by main.tex
├── results/
│   ├── tables/       # source audit, baseline results and monthly reconciliation
│   ├── final_review/ # five rankings, actual picks, errors and robustness exports
│   └── figures/      # EDA and final robustness visualisations
├── src/              # complete data, model, robustness, figure and test scripts
├── requirements.txt  # pinned Python dependencies
├── run_pipeline.sh
├── run_pipeline.ps1
├── FINAL_SUBMISSION_CHECKLIST.md
└── GITHUB_PUBLISH.md
```

## Data sources and provenance

### State/UT modelling data

The primary modelling table is Annexure-I of Government of India, Rajya Sabha Unstarred Question No. 1507, answered 15 December 2023. It contains State/UT-wise monthly inter-State portability transactions from October 2022 through September 2023.

Source PDF: <https://sansad.in/getFile/annex/262/AU1507.pdf?source=pqars>

The Government's OGD catalog is also documented: <https://data.gov.in/catalog/one-nation-one-ration-card-onorc-plan>. The public listing identifies an API-enabled State-wise resource and `txn_count`, but at the audit date it listed granularity as “Others” and did not expose a verifiable direct monthly file URL or time index. The official parliamentary table was selected because it exposes the State/UT-by-month structure needed for the audit and model.

### Historical context series

Lok Sabha Unstarred Question No. 4505, answered 30 March 2022, reports 32 **national aggregate** monthly inter-State observations from August 2019 through March 2022 (March is partial through 24 March): <https://sansad.in/getFile/loksabhaquestions/annex/178/AU4505.pdf?source=pqals>.

These 32 national observations are not State/UT data and are not merged into the forecasting panel. The later State/UT table starts in October 2022, leaving April--September 2022 without comparable observations. The project preserves this gap and does not interpolate.

### Later annual observations

Lok Sabha Unstarred Question No. 5416 (25 March 2026) contains State/UT annual inter-State totals for 2024 and 2025. These annual figures are not merged into a monthly panel. A separate Rajya Sabha reply with year-wise portability totals was not treated as inter-State-only monthly data. Sources and reasons for exclusion are discussed in the report bibliography and `docs/DATA_AUDIT.md`.

## Audit results

The State/UT table has 36 x 12 = 432 possible cells:

- 297 numeric values (68.75%)
- 115 dash-coded cells (26.62%)
- 20 blank cells (4.63%)
- 13 of 36 State/UTs have all 12 values, forming a balanced modelling panel of 156 rows

Dashes and blanks are kept as different missing-status categories and never silently converted to zero. The sum of numeric State/UT values reconciles to the published national monthly grand total for all 12 months. A second keyed digital transcription matches all 432 primary cells; this check is recorded as a digital comparison, not independent human sign-off. The team must visually verify the source cells using `data/audit/source_cell_provenance.csv` before final submission.

## Models and evaluation

### Forecasting models

- Naive last-value baseline: next-month forecast equals the latest observed monthly count.
- Linear Regression: standardised numerical predictors and one-hot State/UT identity; log1p target.
- Random Forest: 400 trees, max depth 4, minimum leaf size 3, max feature fraction 0.8, random seed 42; log1p target.

Chronological expanding-window design:

- Initial training target months: November 2022--April 2023 (78 State-month examples).
- Validation: May and June 2023 (26 forecasts).
- Test: July--September 2023 (39 forecasts).

No random train/test shuffle is used. No annual seasonal feature is fitted because only one annual cycle is available.

### Five equal-budget ranking approaches

Each method selects exactly three State/UTs per test month:

1. Forecast-only ranking.
2. Prior-exceedance count over the latest up-to-three months, using a State-specific 75th-percentile threshold frozen from initial training targets.
3. Growth-only ranking using one-month log growth.
4. State-relative standardised forecast (z-score of the log forecast against the State's initial-training log-count distribution).
5. PPS: equal-weight mean of within-month percentile ranks for forecast level, recent log growth, up-to-three-month coefficient of variation and deviation from the recent peak.

### Key results (test data)

Forecasting:

| Model | Test MAE | Test RMSE | WAPE |
|---|---:|---:|---:|
| Naive last value | 5,254.21 | 19,030.03 | 15.16% |
| Random Forest | 8,573.11 | 27,515.99 | 24.74% |
| Linear Regression | 11,857.17 | 37,980.85 | 34.21% |

Mean top-three ranking results over only three test months:

| Ranking | Precision@3 | Recall@3 | Hit rate@3 | Spearman vs actual count |
|---|---:|---:|---:|---:|
| Forecast-only | 0.333 | 0.250 | 0.667 | 0.973 |
| Prior-exceedance | 0.889 | 0.667 | 1.000 | 0.191 |
| Growth-only | 0.667 | 0.500 | 1.000 | 0.245 |
| State-relative z-forecast | 0.889 | 0.667 | 1.000 | 0.015 |
| PPS | 0.778 | 0.583 | 1.000 | 0.525 |

Prior-exceedance and State-relative forecasts tie at the highest mean precision@3. PPS beats forecast-only on the surge precision measure but does not beat those two alternatives. Forecast-only has the strongest agreement with raw count ranking. This is a trade-off between detecting State-relative high activity and preserving the overall count order; it is not evidence that one method is universally best.

State-normalised and leave-Delhi-out results are in `results/final_review/`. The leave-Delhi-out differences between naive and random forest are small on normalised MAE and only three test months, so they are not treated as decisive.

## Reproduce the complete project

Test environment: Python 3.13.5 with the exact pinned versions in `requirements.txt`:

- pandas 2.2.3
- numpy 2.3.5
- matplotlib 3.10.8
- scikit-learn 1.8.0
- scipy 1.17.0

Create and activate a virtual environment, then run:

```bash
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python src/run_all.py
```

The script rebuilds the raw/processed panels and reconciliation tables, V2 models, second keyed transcription check, five ranking methods, top-three selections, State-normalised and leave-Delhi-out errors, historical national context series, provenance register, visualisations and automated assertions.

To compile the paper:

```bash
cd report
pdflatex -interaction=nonstopmode -halt-on-error main.tex
pdflatex -interaction=nonstopmode -halt-on-error main.tex
```

Alternatively run `./run_pipeline.sh` on macOS/Linux or `./run_pipeline.ps1` in Windows PowerShell from the repository root (after installing pdfLaTeX).

## GitHub publication

The project folder is prepared for GitHub, but a live repository URL must be created by the team. The current connected integration did not expose a repository-creation operation. Follow `GITHUB_PUBLISH.md`, publish a **public** repository, test it while signed out and insert the real URL into `report/main.tex`. Do not use the suggested URL in that file until the repository actually exists.

## Academic and AI-use disclosure

ChatGPT substantially assisted with project planning, public-source discovery, drafting/debugging scripts, running the analysis and editing the report. This disclosure is intentional. The package does not claim a detector-based percentage and does not certify that AI-assisted text/code is under the course's 20% threshold. The team must understand and independently verify the source transcription, code, outputs and citations, make its own contribution to the final analysis and writing, and follow the instructor's stated policy. Do not use paraphrasing or detector manipulation as a substitute for original team work.

## Limitations

- Only 13 of 36 State/UT rows are complete and included in model training.
- Source dash/blank semantics are unspecified; missingness may not be random.
- Reporting coverage and published totals change sharply around April 2023; the source does not explain why.
- The model has six initial target observations per State/UT and three test months.
- Delhi dominates pooled count totals and error; normalised/leave-Delhi-out analyses help diagnose but do not remove all uncertainty.
- The longer 2019--2022 series is national-only and separated from the State/UT panel by a six-month gap.
- No operational benefit, causal effect, seasonal migration corridor or procurement rule is validated.
