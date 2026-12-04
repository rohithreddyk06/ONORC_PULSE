# ONORC-PULSE Final Submission Checklist

This checklist supersedes the earlier second-review checklist. It reflects the V2 professor feedback and the final-review experiments now included in this package.

## Automated work completed in the project package

- [x] Audited 36 State/UT rows x 12 months (432 possible source cells).
- [x] Retained 297 numeric, 115 dash-coded and 20 blank source-cell statuses separately.
- [x] Reconciled all 12 monthly numeric State/UT sums to official published grand totals.
- [x] Generated a 432-row page/row/month-column/cell provenance register.
- [x] Generated a second keyed digital transcription and exact cell comparison (432 matches, zero mismatches).
- [x] Rebuilt naive, Linear Regression and Random Forest rolling-origin forecast results.
- [x] Compared forecast-only, prior-exceedance, growth-only, State-relative standardised forecast and PPS rankings at a fixed top-three budget.
- [x] Exported actual top-three selections and threshold-defined outcomes by method and month.
- [x] Computed State-normalised error summaries.
- [x] Re-ran validation/test experiments with Delhi excluded.
- [x] Added the separate 32-month national-only historical context (Aug 2019-Mar 2022), retaining the Apr-Sep 2022 gap.
- [x] Added pipeline assertions and a one-command run orchestrator.
- [x] Compiled the IEEE paper to five pages, within the six-page maximum.

## Team sign-off and publication still required

- [ ] One team member visually checks every source cell against the Parliamentary PDF using `data/audit/source_cell_provenance.csv`.
- [ ] A second team member independently checks the transcription or records and resolves any differences.
- [ ] All three members understand the data audit, model split, feature construction, thresholds, ranking metrics and limitations.
- [ ] Re-run `python src/run_all.py` from a fresh clone and confirm the key outputs.
- [ ] Create and publish the public GitHub repository following `GITHUB_PUBLISH.md`.
- [ ] Test repository visibility while signed out and confirm the README, data, scripts and outputs can be accessed.
- [ ] Insert the actual live GitHub URL into `report/main.tex`, recompile, and replace the final PDF.
- [ ] Confirm whether the raw transcription may be redistributed; if not, publish source retrieval instructions and permitted derived outputs only.
- [ ] Verify all sources and references against the original official documents.
- [ ] Review and accurately retain the AI-use declaration. This package does not certify compliance with the course's 20% AI-content threshold.
- [ ] Final proofread and approval by all three team members.

## Do not claim

- Do not claim a live GitHub URL until the repository exists and has been tested signed out.
- Do not claim independent human transcription verification until a team member has signed it off.
- Do not claim PPS is the best ranking method: two alternatives have higher mean precision@3 in this three-month test.
- Do not claim operational effectiveness, nationwide forecast validity, causality, seasonal migration corridor detection or procurement benefit.
- Do not claim any AI-detector percentage or 20% compliance without the course's accepted assessment.
