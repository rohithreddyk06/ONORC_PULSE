# Data audit and source decisions

## Primary State/UT-month source

Government of India, Rajya Sabha Unstarred Question No. 1507, answered 15 December 2023, Annexure-I: <https://sansad.in/getFile/annex/262/AU1507.pdf?source=pqars>.

Coverage: 36 State/UTs, October 2022--September 2023 (12 months), 432 possible cells.

| Cell status | Count | Share |
|---|---:|---:|
| Numeric | 297 | 68.75% |
| Dash-coded | 115 | 26.62% |
| Blank | 20 | 4.63% |
| Total | 432 | 100% |

Thirteen State/UTs have complete 12-month histories (156 observations). The other 23 are not imputed into the main modelling panel. Two (Manipur and Lakshadweep) have no numeric values; 21 have partial coverage.

The complete units are Dadra and Nagar Haveli and Daman and Diu, Delhi, Goa, Gujarat, Haryana, Jammu and Kashmir, Jharkhand, Kerala, Madhya Pradesh, Odisha, Sikkim, Tamil Nadu and Uttarakhand.

## Monthly arithmetic reconciliation

The sum of numeric State/UT entries matches the official national grand total in all 12 months. Output: `results/tables/monthly_reconciliation_audit.csv`.

This is an arithmetic consistency check. It does not prove the meaning of dashes or blanks. They are retained as status categories, not zero counts.

## Second cell-level digital check and provenance

- `data/audit/secondary_source_transcription.csv`: second keyed transcription of the Annexure-I cells.
- `data/audit/transcription_cell_comparison.csv`: 432 cell-by-cell matches, zero discrepancies.
- `data/audit/transcription_check_summary.json`: method and caveat.
- `data/audit/source_cell_provenance.csv`: source PDF page, annexure row, month column, source raw cell, cell coordinate and source URL for each of 432 cells.

This is a second digital transcription pass. It is not an independent human verification. Before submission, a team member must visually inspect the source cells in the original PDF against the provenance register, and a second team member should independently check the flagged/ambiguous cells. Record names/date and any corrections in a signed team audit log.

## Reporting discontinuity

Numeric State/UT rows fall from 31 in March 2023 to 20 in April 2023. Published total falls from 468,744 to 319,368 (31.9%). The source does not explain the change. The report does not attribute it to migration, demand or any single operational cause.

## OGD catalog audit

The OGD ONORC catalog is <https://data.gov.in/catalog/one-nation-one-ration-card-onorc-plan>. It describes the inter-State resource as State-wise and labels `txn_count`; the listing indicated API availability but displayed granularity as “Others” and did not expose a verifiable monthly State/UT file/time index at the time of this audit. The parliamentary annexure was used for the modelling panel because it explicitly provides a twelve-month State/UT table.

## Longer historical source (context only)

Lok Sabha Unstarred Question No. 4505, answered 30 March 2022, Annexure-III: <https://sansad.in/getFile/loksabhaquestions/annex/178/AU4505.pdf?source=pqals>.

This source supplies 32 national aggregate monthly inter-State totals from August 2019 through March 2022; March 2022 is partial through 24 March. It is not State/UT data. The later State/UT series starts October 2022; April--September 2022 has no comparable monthly observation in the sources used here. The two segments are preserved separately in `data/reference/national_interstate_monthly_context_with_gap.csv`; no interpolation or stitching is performed.

## Later data not merged

Lok Sabha Unstarred Question No. 5416 (25 March 2026) reports annual State/UT inter-State totals for 2024 and 2025. Annual observations cannot be merged into this monthly panel. Rajya Sabha Unstarred Question No. 2754 (17 March 2026) reports year-wise portability totals but does not establish the required inter-State-only monthly structure; it is excluded from the panel.
