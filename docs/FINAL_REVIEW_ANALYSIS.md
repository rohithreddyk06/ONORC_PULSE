# Final-review additional analysis

## Why the additional work was performed

The second-review evaluation asked for four alternative rankings at the same top-three budget, actual selections and outcomes for each test month, State-normalised errors, and a leave-Delhi-out evaluation. It also requested a search for longer consistently reported monthly observations.

## Five equal-budget ranking methods

All methods rank the same 13 complete State/UT series and select exactly three units for each of July, August and September 2023.

1. **Forecast-only:** rank the naive selected-model forecast count.
2. **Prior-exceedance:** count the latest up-to-three pre-forecast observations above each unit's State-specific threshold. The threshold is the 75th percentile of the six initial training target observations and is frozen before test evaluation.
3. **Growth-only:** rank one-month log growth at the forecast origin.
4. **State-relative standardised forecast:** z-score the log of the forecast against the State/UT's initial-training log-count mean and standard deviation.
5. **PPS:** equal-weight average of within-month percentile ranks for forecast level, recent log growth, recent coefficient of variation and deviation from the recent three-month maximum.

### Average results over three test months

| Ranking | Precision@3 | Recall@3 | Hit rate@3 | Spearman vs actual count |
|---|---:|---:|---:|---:|
| Forecast-only | 0.333 | 0.250 | 0.667 | 0.973 |
| Prior-exceedance | 0.889 | 0.667 | 1.000 | 0.191 |
| Growth-only | 0.667 | 0.500 | 1.000 | 0.245 |
| State-relative z-forecast | 0.889 | 0.667 | 1.000 | 0.015 |
| PPS | 0.778 | 0.583 | 1.000 | 0.525 |

The prior-exceedance and State-relative methods tie for the highest mean precision@3. PPS does not win this comparison. Forecast-only ranking has the strongest correlation with raw count ranking, illustrating that surge identification and volume ordering are different objectives. These averages are based on three test months only.

## State-normalised and leave-Delhi-out forecast errors

State-normalised MAE is each State/UT's test MAE divided by its mean initial-training target count, then macro-averaged across State/UTs.

### Full 13-unit panel

| Model | Pooled test MAE | Macro state-normalised MAE |
|---|---:|---:|
| Naive last value | 5,254.21 | 40.91% |
| Random forest | 8,573.11 | 41.58% |
| Linear regression | 11,857.17 | 49.82% |

### Delhi excluded (12 units)

| Model | Test MAE | Test RMSE | WAPE | Macro state-normalised MAE |
|---|---:|---:|---:|---:|
| Naive last value | 1,026.17 | 1,972.27 | 13.35% | 42.77% |
| Random forest | 1,367.18 | 2,643.79 | 17.79% | 42.40% |
| Linear regression | 1,672.34 | 3,490.40 | 21.76% | 49.14% |

Excluding Delhi changes the validation-selected model to Random Forest, but the naive model has lower test MAE and RMSE. Macro normalised MAE is very close for naive and random forest (42.77% vs. 42.40%); the 0.37-point difference across three test months is not treated as decisive.

## Longer time-series search

Lok Sabha Unstarred Question 4505, answered 30 March 2022, includes 32 national-level monthly inter-State transaction observations from August 2019 to March 2022. March 2022 is a partial month through 24 March. This source is national aggregate data, not State/UT-by-month data. The later Rajya Sabha Q1507 State/UT table begins in October 2022. The six-month gap from April to September 2022 is retained; these segments are not merged into a continuous State-level series and no missing months are interpolated.

## Interpretation

These extensions address the professor's requested tests but do not cure the original data limitation. The three-month test is small, repeated State/UTs are not independent across months, complete-case selection can bias the sample, and the raw monthly series has a reporting/coverage discontinuity. PPS remains an exploratory composite, not a proven operational alert method.
