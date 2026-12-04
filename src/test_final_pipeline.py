"""Lightweight assertions for the ONORC-PULSE final-review package."""
from pathlib import Path
import json
import re
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
raw = pd.read_csv(ROOT / "data/raw/rajya_sabha_2023_annexure1_state_month_raw.csv")
assert len(raw) == 432, f"Expected 432 source cells, found {len(raw)}"
assert int(raw.txn_count.notna().sum()) == 297
assert int(raw.source_cell_status.eq("dash_unreported").sum()) == 115
assert int(raw.source_cell_status.eq("blank_cell").sum()) == 20

monthly = pd.read_csv(ROOT / "results/tables/monthly_reconciliation_audit.csv")
assert len(monthly) == 12
assert (monthly.difference_vs_official_total == 0).all()

check = json.loads((ROOT / "data/audit/transcription_check_summary.json").read_text())
assert check["matched_cells"] == 432 and check["mismatched_cells"] == 0
provenance = pd.read_csv(ROOT / "data/audit/source_cell_provenance.csv")
assert len(provenance) == 432
assert provenance[["source_pdf_page", "annexure_table_row", "annexure_table_column", "cell_coordinate"]].notna().all().all()

rank_by_month = pd.read_csv(ROOT / "results/final_review/ranking_metrics_by_month.csv")
assert len(rank_by_month) == 15
assert rank_by_month.ranking_method.nunique() == 5
assert rank_by_month.k.eq(3).all()
assert set(rank_by_month.ranking_method) == {
    "Forecast-only", "Prior-exceedance", "Growth-only", "State-relative z-forecast", "PPS"
}
rank_summary = pd.read_csv(ROOT / "results/final_review/ranking_metrics_summary.csv")
assert len(rank_summary) == 5
picks = pd.read_csv(ROOT / "results/final_review/top3_selected_units_by_month.csv")
assert len(picks) == 45
assert picks.groupby(["target_month", "ranking_method"]).size().eq(3).all()
assert picks.groupby("target_month").ranking_method.nunique().eq(5).all()

full_norm = pd.read_csv(ROOT / "results/final_review/full_panel_state_normalised_error_summary_by_model.csv")
assert len(full_norm) == 3
leave_norm = pd.read_csv(ROOT / "results/final_review/leave_delhi_out_state_normalised_error_summary_by_model.csv")
assert len(leave_norm) == 3
leave = pd.read_csv(ROOT / "results/final_review/leave_delhi_out_test_metrics.csv")
assert len(leave) == 3
leave_predictions = pd.read_csv(ROOT / "results/final_review/leave_delhi_out_predictions.csv")
assert not leave_predictions.state_ut.eq("Delhi").any()

hist = pd.read_csv(ROOT / "data/reference/national_interstate_monthly_2019-08_to_2022-03.csv")
assert len(hist) == 32
assert hist.month.iloc[0] == "2019-08" and hist.month.iloc[-1] == "2022-03"
assert int(hist.inter_state_transactions.sum()) == 2465013
context = pd.read_csv(ROOT / "data/reference/national_interstate_monthly_context_with_gap.csv")
assert len(context) == 44
assert not context.month.isin([f"2022-{m:02d}" for m in range(4, 10)]).any()

figures = [
    "final_five_ranking_precision.png",
    "final_state_normalised_error.png",
    "final_leave_delhi_out_errors.png",
    "national_historical_context_with_gap.png",
]
for name in figures:
    assert (ROOT / "results/figures" / name).exists(), f"Missing figure: {name}"


# Every image referenced by the IEEE source must be present in report/figures.
tex = (ROOT / "report/main.tex").read_text()
figure_names = re.findall(r"\\includegraphics(?:\[[^]]*\])?\{figures/([^}]+)\}", tex)
assert figure_names, "No figures were found in the LaTeX source"
for name in figure_names:
    assert (ROOT / "report/figures" / name).exists(), f"Missing LaTeX figure: {name}"

print("PASS: 432 source cells; statuses; 12 reconciliations; 432-cell second check; 432 provenance rows; five rankings; 45 top-three picks; full-panel/leave-Delhi-out errors; 32-month separate national context; figures.")
