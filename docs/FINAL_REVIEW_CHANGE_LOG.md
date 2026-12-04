# Final-review change log against V2 professor feedback

| Professor's final-review request | Implementation in this package | Remaining qualification |
|---|---|---|
| Publish transcribed data with page/cell provenance | 432-row provenance register includes source PDF page, annexure row, month column, raw cell, coordinate, source URL | Team still needs visual source sign-off |
| Missing-status flags | Raw table separately retains numeric, dash and blank cells | Meaning of dash/blank is unspecified by source |
| Exact package versions and scripts | requirements.txt pins packages; `src/run_all.py` orchestrates the complete pipeline | Fresh-clone rerun by team is still required |
| Second transcription check beyond monthly totals | Second keyed digital transcription matches 432/432 cells | Digital check is not independent human verification |
| Compare prior-exceedance ranking | Implemented, same top-three budget | Only three test months |
| Compare growth-only ranking | Implemented, same top-three budget | Only three test months |
| Compare State-relative standardised forecast | Implemented, same top-three budget | Low Spearman correlation indicates different ranking objective |
| Report each test month's actual selected units and outcomes | `top3_selected_units_by_month.csv` records selected units, actual values, thresholds and surge flag; paper Table V summarises these | Team should check names/flags against CSV before final upload |
| State-normalised and leave-Delhi-out errors | Implemented; per-state and model-level CSVs | Small three-month sample remains fragile |
| Seek longer monthly observations | Added separate 32-month national-only historical context from Aug 2019-Mar 2022 | Not State/UT granular; separated by Apr-Sep 2022 gap, so cannot extend the State/UT model |
| Public GitHub project URL | GitHub-ready source package and `GITHUB_PUBLISH.md` included | No live repo URL yet; team must create a public repo, push, test signed-out access and insert URL |

## Final conclusions

The naive last-value forecast remains the pooled-error winner on the 13-unit panel. Prior-exceedance and State-relative standardised forecast each reach mean precision@3 of 0.889, while PPS reaches 0.778. PPS does not outperform the strongest alternatives on the test surge metric. Leave-Delhi-out results do not establish a stable complex-model advantage. All results remain exploratory.
