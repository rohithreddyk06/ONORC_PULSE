# Change log against first-review feedback

| Professor feedback item | Response in second-review package |
|---|---|
| Audit official source schema, coverage, granularity and reporting changes | Audited OGD catalog metadata (API availability indicated; granularity listed as “Others”, with file size/download/reference URL unavailable); used official Rajya Sabha monthly annexure with an explicit month index; reported 36 x 12 cell audit; retained dash/blank statuses; reconciled 12 monthly state sums; documented March-April reporting/volume break without assigning cause. |
| Publish matched panel counts before seasonal or surge modelling | Report includes 432 expected cells, 297 numeric, 115 dash-coded, 20 blank; 13 complete series / 156 records; 78 initial train examples, 26 validation forecasts and 39 test forecasts. No seasonal model used because only one cycle is available. |
| Run feasible naive, linear and tree baselines with rolling-origin validation | Compared naive last value, linear regression and random forest with an expanding-window temporal design. Validation and test metrics are published. |
| Compare forecast-only rankings with PPS using forecast and alert metrics | Evaluated MAE/RMSE/WAPE for forecasting and Precision@3, Recall@3, Hit Rate@3 and Spearman correlation for alert ranking; included threshold sensitivity. |
| Replace rubric checklists and drafting instructions with empirical study content | The second-review paper does not repeat V1's rubric alignment table or IEEE formatting instructions. It includes data audit, model methods, results, discussion, limitations and conclusion. |
| Publish GitHub repo and actual AI disclosure | A repository-ready package and reproducibility instructions are included. GitHub publication and actual URL insertion remain a team action; no URL is fabricated. AI assistance is disclosed in the report. |
| PPS contribution untested; keep SHAP separate from PPS | PPS is back-tested independently from model explanation. SHAP is not claimed; its non-use for the naive selected model is explained. |

## Limitations retained rather than concealed

- The OGD catalog did not expose a machine-readable monthly State/UT download in its public listing at audit time.
- The modelling data is an official parliamentary monthly table, manually transcribed and sum-reconciled.
- Only 13 of 36 State/UTs have complete 12-month rows.
- Dash and blank semantics are not specified by source.
- Only 12 months of history and three test months are available.
- The naive baseline outperforms both fitted ML regressors.
- PPS improves top-three surge capture in this small test but reduces rank correlation; general advantage is not established.
