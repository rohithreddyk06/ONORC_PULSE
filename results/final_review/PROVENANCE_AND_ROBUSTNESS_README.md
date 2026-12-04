# Final-review provenance and robustness outputs

- `data/audit/source_cell_provenance.csv`: one row per State/UT-month cell, including source PDF page, table row, month column and raw printed value.
- `data/audit/secondary_source_transcription.csv`: second keyed transcription from the official Annexure-I rendered table.
- `data/audit/transcription_cell_comparison.csv`: cell-by-cell primary/secondary comparison.
- `data/audit/transcription_check_summary.json`: digital second-pass check summary. This is not an independent human sign-off; a team member must verify against the source PDF.
- `results/final_review/ranking_metrics_by_month.csv`: five ranking methods by test month using the same top-three budget.
- `results/final_review/top3_selected_units_by_month.csv`: actual selected State/UT units and subsequent observed outcomes.
- `results/final_review/*state_normalised*`: per-State and macro State-normalised errors.
- `results/final_review/leave_delhi_out_*`: model metrics and predictions after excluding Delhi.
- `results/final_review/full_vs_leave_delhi_out_model_errors.csv`: pooled error comparison with/without Delhi.

State-relative z forecasts use the initial training-window distribution. Prior-exceedance scores count exceedances among up to the latest three observations available at each forecast origin. Surge thresholds remain the frozen State-specific 75th percentiles of the initial six training target observations.
