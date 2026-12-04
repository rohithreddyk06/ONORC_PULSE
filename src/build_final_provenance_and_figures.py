"""Build source-cell provenance register and final-review robustness figures."""
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
AUD=ROOT/'data/audit'; RES=ROOT/'results/final_review'; FIG=ROOT/'results/figures'
AUD.mkdir(exist_ok=True,parents=True); RES.mkdir(exist_ok=True,parents=True); FIG.mkdir(exist_ok=True,parents=True)
raw=pd.read_csv(ROOT/'data/raw/rajya_sabha_2023_annexure1_state_month_raw.csv',dtype={'txn_count_raw':str})
sec=pd.read_csv(AUD/'secondary_source_transcription.csv',dtype={'secondary_transcription_raw':str})
# Provenance row/cell index comes from the official Annexure-I table order.
prov=raw.merge(sec[['state_ut','month','annexure_table_row','annexure_table_column','source_location','source_url']],on=['state_ut','month'],how='left',validate='one_to_one')
prov['source_document']='Government of India, Rajya Sabha Unstarred Question No. 1507, answered 15 Dec 2023, Annexure-I'
prov['source_pdf_page']=np.where(prov.annexure_table_row<=18,3,4)
prov['source_table']='Statement showing month-wise inter-State transactions for the last twelve months under ONORC'
prov['cell_coordinate']=prov.apply(lambda x:f"R{x.annexure_table_row:02d}C{x.annexure_table_column:02d}",axis=1)
prov['source_cell_raw_value']=prov.txn_count_raw
prov['source_cell_status']=prov.source_cell_status
prov['primary_transcription']='data/raw/rajya_sabha_2023_annexure1_state_month_raw.csv'
prov['secondary_check']='data/audit/secondary_source_transcription.csv'
prov[['state_ut','month','source_cell_raw_value','source_cell_status','source_pdf_page','annexure_table_row','annexure_table_column','cell_coordinate','source_location','source_document','source_table','source_url','primary_transcription','secondary_check']].to_csv(AUD/'source_cell_provenance.csv',index=False)

# Robustness plots
plt.rcParams.update({'font.size':9,'axes.titlesize':11,'axes.labelsize':9,'figure.dpi':170})
metrics=pd.read_csv(RES/'ranking_metrics_by_month.csv')
order=['Forecast-only','Prior-exceedance','Growth-only','State-relative z-forecast','PPS']
fig,ax=plt.subplots(figsize=(8.3,4.2))
for name in order:
    g=metrics[metrics.ranking_method.eq(name)].sort_values('target_month')
    ax.plot(g.target_month,g.precision_at_3,marker='o',linewidth=1.8,label=name)
ax.set_ylim(-.04,1.04); ax.set_ylabel('Precision@3'); ax.set_xlabel('Test month')
ax.set_title('Top-three surge precision by ranking method')
ax.grid(True,alpha=.25); ax.legend(ncol=2,fontsize=8); fig.tight_layout()
fig.savefig(FIG/'final_five_ranking_precision.png',bbox_inches='tight'); plt.close(fig)

state=pd.read_csv(RES/'full_panel_state_normalised_error_summary_by_model.csv')
fig,ax=plt.subplots(figsize=(6.8,3.8))
state=state.sort_values('macro_state_normalised_mae_pct')
ax.bar(state.model,state.macro_state_normalised_mae_pct)
ax.set_ylabel('Macro State-normalised MAE (%)')
ax.set_title('State-normalised test error: 13-State panel')
ax.tick_params(axis='x',rotation=12); ax.grid(axis='y',alpha=.25); fig.tight_layout()
fig.savefig(FIG/'final_state_normalised_error.png',bbox_inches='tight'); plt.close(fig)

full=pd.read_csv(ROOT/'results/tables/model_metrics.csv')
nd=pd.read_csv(RES/'leave_delhi_out_test_metrics.csv')
full=full[full.split.eq('test')][['model','MAE','RMSE']].copy(); full['panel']='13 complete States/UTs'
nd=nd[['model','MAE','RMSE']].copy(); nd['panel']='12 States/UTs (Delhi excluded)'
both=pd.concat([full,nd],ignore_index=True)
both.to_csv(RES/'full_vs_leave_delhi_out_model_errors.csv',index=False)
fig,ax=plt.subplots(figsize=(7.2,4.0))
labels=[]; vals=[]
for name in ['Naive last value','Linear regression','Random forest']:
    for panel in ['13 complete States/UTs','12 States/UTs (Delhi excluded)']:
        r=both[(both.model==name)&(both.panel==panel)].iloc[0]
        labels.append(name.replace(' last value','')+'\n'+('all' if panel.startswith('13') else 'no Delhi'))
        vals.append(r.MAE)
ax.bar(labels,vals); ax.set_ylabel('Test MAE (transactions)')
ax.set_title('Test MAE with and without Delhi')
ax.grid(axis='y',alpha=.25); ax.tick_params(axis='x',labelsize=8); fig.tight_layout()
fig.savefig(FIG/'final_leave_delhi_out_errors.png',bbox_inches='tight'); plt.close(fig)

# top-three selected units table is already generated; add concise summary metadata.
summary=pd.read_json(RES/'final_robustness_metadata.json',typ='series')
(RES/'PROVENANCE_AND_ROBUSTNESS_README.md').write_text('''# Final-review provenance and robustness outputs\n\n- `data/audit/source_cell_provenance.csv`: one row per State/UT-month cell, including source PDF page, table row, month column and raw printed value.\n- `data/audit/secondary_source_transcription.csv`: second keyed transcription from the official Annexure-I rendered table.\n- `data/audit/transcription_cell_comparison.csv`: cell-by-cell primary/secondary comparison.\n- `data/audit/transcription_check_summary.json`: digital second-pass check summary. This is not an independent human sign-off; a team member must verify against the source PDF.\n- `results/final_review/ranking_metrics_by_month.csv`: five ranking methods by test month using the same top-three budget.\n- `results/final_review/top3_selected_units_by_month.csv`: actual selected State/UT units and subsequent observed outcomes.\n- `results/final_review/*state_normalised*`: per-State and macro State-normalised errors.\n- `results/final_review/leave_delhi_out_*`: model metrics and predictions after excluding Delhi.\n- `results/final_review/full_vs_leave_delhi_out_model_errors.csv`: pooled error comparison with/without Delhi.\n\nState-relative z forecasts use the initial training-window distribution. Prior-exceedance scores count exceedances among up to the latest three observations available at each forecast origin. Surge thresholds remain the frozen State-specific 75th percentiles of the initial six training target observations.\n''')
print('provenance rows',len(prov),'plots written')
