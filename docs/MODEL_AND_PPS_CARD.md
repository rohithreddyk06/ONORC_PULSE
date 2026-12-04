# Model, ranking and evaluation card

## Forecast target and panel

Target: next-month State/UT inter-State transaction count. Model sample: 13 State/UTs with complete 12-month histories (156 panel observations; 143 one-step target rows).

## Features

- Current `log1p` transaction count
- One-month log growth
- Rolling mean and standard deviation over up to three prior/current observations
- Rolling coefficient of variation
- Time index
- State/UT categorical identity for fitted models

All features use only information available at the forecast origin. Annual seasonal features are not used because only one annual cycle is available.

## Forecast models

1. Naive last value: next-month forecast equals the most recent count.
2. Linear Regression: standardised numerical predictors plus one-hot State/UT; target `log1p(count)`.
3. Random Forest: 400 estimators, max depth 4, min leaf size 3, max feature fraction 0.8, random state 42; target `log1p(count)`.

## Temporal split

- Training targets: Nov 2022-Apr 2023 (78 State-month examples).
- Validation: May and Jun 2023 (26 forecasts).
- Test: Jul-Sep 2023 (39 forecasts).
- Expanding-origin fitting, no random shuffling.
- Model selection by validation RMSE.

## Test forecasting results

| Model | Test MAE | Test RMSE | WAPE |
|---|---:|---:|---:|
| Naive last value | 5,254.21 | 19,030.03 | 15.16% |
| Random forest | 8,573.11 | 27,515.99 | 24.74% |
| Linear regression | 11,857.17 | 37,980.85 | 34.21% |

## Surge definition

A surge is a State/UT's next-month count above its State-specific 75th percentile computed from the six initial training target observations (Nov 2022-Apr 2023). The threshold is frozen before the Jul-Sep 2023 test period.

## Ranking methods (top-three budget per month)

- Forecast-only: selected model forecast count.
- Prior-exceedance: number of the latest up-to-three prior observations above the frozen threshold.
- Growth-only: one-month log growth.
- State-relative z-forecast: standardised log forecast using the State's initial training target log-count mean and standard deviation.
- PPS: equal-weight average of within-month percentile ranks for forecast level, recent growth, up-to-three-month coefficient of variation and forecast deviation from the recent maximum.

## Mean ranking metrics over three test months

| Ranking | Precision@3 | Recall@3 | Hit rate@3 | Spearman |
|---|---:|---:|---:|---:|
| Forecast-only | 0.333 | 0.250 | 0.667 | 0.973 |
| Prior-exceedance | 0.889 | 0.667 | 1.000 | 0.191 |
| Growth-only | 0.667 | 0.500 | 1.000 | 0.245 |
| State-relative z-forecast | 0.889 | 0.667 | 1.000 | 0.015 |
| PPS | 0.778 | 0.583 | 1.000 | 0.525 |

The highest mean precision is tied by prior-exceedance and State-relative z-forecast. PPS does not win the current sample. The forecast-only ranking best preserves raw count order. The trade-off is exploratory; three test months and four surge cases per month are too few to establish operational performance.

## State-normalised error and Delhi exclusion

Each State's MAE is divided by its mean initial-training target count and macro-averaged across States. In the full panel, macro normalised MAE was 40.91% (naive), 41.58% (random forest) and 49.82% (linear regression). Excluding Delhi, the corresponding values were 42.77%, 42.40% and 49.14%. The small 0.37-point difference between naive and random forest is not treated as decisive.

## Explainability

SHAP is not applied to the selected naive baseline because it has no fitted feature-attribution structure. Ranking components are recorded explicitly in the ranking-score output. SHAP may be considered if a feature-based model is retained on a longer and more stable series.

## Main limitations

Only 13 of 36 State/UTs are complete; there are six initial training target observations per unit and three test months; the source has a reporting discontinuity; Delhi strongly affects pooled count-scale error; and the older 32-month historical source is national aggregate only and cannot extend the State/UT panel.
