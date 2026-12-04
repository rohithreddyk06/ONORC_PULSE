from pathlib import Path
import shutil
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / 'results' / 'figures'
FIG.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({'font.size': 8, 'axes.titlesize': 9, 'axes.labelsize': 8, 'figure.dpi': 220})

# Figure 1: reported national monthly counts, cross-checked to the parliamentary totals.
a = pd.read_csv(ROOT/'results/tables/monthly_reconciliation_audit.csv')
fig, ax = plt.subplots(figsize=(6.8, 2.45))
ax.plot(pd.to_datetime(a.month), a.official_published_grand_total/1000, marker='o', linewidth=1.7)
ax.set_ylabel('Transactions (thousands)')
ax.set_xlabel('Month')
ax.set_title('Official monthly inter-State ONORC transaction totals')
ax.grid(True, alpha=.25)
fig.autofmt_xdate(rotation=0)
fig.tight_layout()
fig.savefig(FIG/'paper_national_trend.png', bbox_inches='tight')
plt.close(fig)

# Figure 2: coverage categories across all 36 State/UT series.
s = pd.read_csv(ROOT/'results/tables/state_coverage_audit.csv')
counts = [int((s.reported_months==12).sum()), int(((s.reported_months>0)&(s.reported_months<12)).sum()), int((s.reported_months==0).sum())]
labels = ['Complete (12/12)', 'Partial (1-11/12)', 'No numeric cells']
fig, ax = plt.subplots(figsize=(4.0, 2.2))
bars = ax.barh(labels[::-1], counts[::-1])
for b, v in zip(bars, counts[::-1]):
    ax.text(v + .25, b.get_y()+b.get_height()/2, str(v), va='center', fontsize=8)
ax.set_xlabel('Number of State/UTs')
ax.set_title('State/UT coverage in the 12-month source table')
ax.set_xlim(0, max(counts)+4)
ax.grid(axis='x', alpha=.25)
fig.tight_layout()
fig.savefig(FIG/'paper_coverage_categories.png', bbox_inches='tight')
plt.close(fig)

# Figure 3: test MAE, labels included.
m = pd.read_csv(ROOT/'results/tables/model_metrics.csv')
m = m[m.split=='test'].sort_values('MAE')
fig, ax = plt.subplots(figsize=(4.0, 2.3))
bars = ax.bar(m.model, m.MAE)
for b, v in zip(bars, m.MAE):
    ax.text(b.get_x()+b.get_width()/2, b.get_height(), f'{v:,.0f}', ha='center', va='bottom', fontsize=7)
ax.set_ylabel('MAE (transactions)')
ax.set_title('Rolling-origin test MAE (Jul-Sep 2023)')
ax.tick_params(axis='x', rotation=12)
ax.grid(axis='y', alpha=.25)
fig.tight_layout()
fig.savefig(FIG/'paper_test_mae.png', bbox_inches='tight')
plt.close(fig)

# Figure 4: precision@3 by target month.
a = pd.read_csv(ROOT/'results/tables/pps_alert_metrics_by_month.csv')
fig, ax = plt.subplots(figsize=(4.0, 2.25))
for name, g in a.groupby('ranking'):
    g = g.sort_values('target_month')
    ax.plot(g.target_month, g.precision_at_k, marker='o', linewidth=1.5, label=name)
ax.set_ylim(-.04, 1.05)
ax.set_ylabel('Precision@3')
ax.set_xlabel('Target month')
ax.set_title('Top-three surge precision: PPS vs forecast-only')
ax.grid(True, alpha=.25)
ax.legend(frameon=False, fontsize=7)
fig.tight_layout()
fig.savefig(FIG/'paper_pps_precision.png', bbox_inches='tight')
plt.close(fig)

# Supporting 13-state heatmap for repository / appendix, not needed in 6-page paper.
panel = pd.read_csv(ROOT/'data/processed/balanced_panel_13_states.csv')
pivot = panel.pivot(index='state_ut', columns='month', values='txn_count')
heat = np.log1p(pivot.to_numpy(dtype=float))
fig, ax = plt.subplots(figsize=(7.2, 3.6))
im = ax.imshow(heat, aspect='auto', interpolation='nearest')
ax.set_yticks(range(len(pivot.index))); ax.set_yticklabels(pivot.index, fontsize=7)
ax.set_xticks(range(len(pivot.columns))); ax.set_xticklabels(pivot.columns, rotation=45, ha='right', fontsize=7)
ax.set_title('Log-transformed monthly activity: 13 complete State/UT series')
fig.colorbar(im, ax=ax, label='log(1 + transactions)')
fig.tight_layout()
fig.savefig(FIG/'complete_panel_heatmap.png', bbox_inches='tight')
plt.close(fig)
REPORT_FIG = ROOT / 'report' / 'figures'
REPORT_FIG.mkdir(parents=True, exist_ok=True)
for path in FIG.glob('paper_*.png'):
    shutil.copy2(path, REPORT_FIG / path.name)
# The final-review ranking figure is built by build_final_provenance_and_figures.py.
rank_fig = FIG / 'final_five_ranking_precision.png'
if not rank_fig.exists():
    raise FileNotFoundError(f'Required final-review figure missing: {rank_fig}')
shutil.copy2(rank_fig, REPORT_FIG / rank_fig.name)
print('Paper figures created in', FIG, 'and copied to', REPORT_FIG)
