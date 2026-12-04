# ONORC-PULSE Final Submission Checklist

## Automated checks completed in this package

- [x] Source dataset has 432 State/UT-month rows.
- [x] Cell statuses: 297 numeric, 115 dash-coded, 20 blank.
- [x] All 12 monthly sums reconcile to official published grand totals.
- [x] A second keyed digital transcription matches 432/432 source cells.
- [x] Page/row/month-column provenance register produced for all 432 cells.
- [x] Naive, Linear Regression and Random Forest rolling-origin results reproduced.
- [x] Five ranking methods compared using the same top-three budget.
- [x] Month-by-month selected State/UTs and observed threshold outcomes exported.
- [x] State-normalised errors computed.
- [x] Leave-Delhi-out validation and test predictions computed.
- [x] National-only longer historical series added as a separate context segment; Apr-Sep 2022 gap retained.
- [x] Automated pipeline assertions pass.
- [x] IEEE paper compiles within six pages.

## Team sign-off still required

- [ ] One team member visually checks every raw State/UT/month cell against the official Parliamentary PDF, using `data/audit/source_cell_provenance.csv`.
- [ ] A second team member independently checks the transcription or records disagreements and resolves them.
- [ ] Team members run the full pipeline from a fresh clone and compare key output hashes/metrics.
- [ ] Team members understand and can explain each model, ranking comparator, metric, threshold and limitation.
- [ ] Confirm that publication of the transcription/derived data is permitted; otherwise publish source retrieval instructions and derived outputs only.
- [ ] Create and publish the public GitHub repository.
- [ ] Test repository visibility while signed out.
- [ ] Insert the actual GitHub URL in the IEEE paper and recompile.
- [ ] Confirm all references and source details against the original sources.
- [ ] Review AI-use declaration and meet the course's AI-content policy. No detector score or 20% compliance is certified by this package.
- [ ] Final proofread by all three team members.
