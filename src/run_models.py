from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error
from scipy.stats import spearmanr

ROOT=Path(__file__).resolve().parents[1]
raw=pd.read_csv(ROOT/'data/processed/state_month_panel_2022-10_to_2023-09.csv')
raw['month']=pd.PeriodIndex(raw['month'],freq='M')
# Complete-case balanced panel: do not turn dash/blank cells into zero.
state_counts=raw.groupby('state_ut').txn_count.count()
complete_states=state_counts[state_counts.eq(12)].index.tolist()
panel=raw[raw.state_ut.isin(complete_states)].copy()
pivot=panel.pivot(index='state_ut',columns='month',values='txn_count')
months=list(pivot.columns)

# Descriptive profile for the complete-case 13-unit panel. Shares are within
# this selected panel only; they are not national shares across all 36 units.
state_profile = panel.groupby('state_ut').txn_count.agg(
    mean_monthly='mean', total_12m='sum', std_monthly='std'
).reset_index()
state_profile['cv_12m'] = state_profile.std_monthly / state_profile.mean_monthly
state_profile['share_of_balanced_panel_pct'] = 100 * state_profile.total_12m / state_profile.total_12m.sum()
state_profile.sort_values('mean_monthly', ascending=False).to_csv(
    ROOT/'results/tables/state_profile_summary.csv', index=False
)

features=[]
for s in complete_states:
    vals=pivot.loc[s]
    for j in range(0,len(months)-1):
        origin=months[j]
        target=months[j+1]
        current=float(vals.iloc[j])
        prev=float(vals.iloc[j-1]) if j>=1 else np.nan
        hist=[float(vals.iloc[k]) for k in range(max(0,j-2),j+1)]
        rolling_mean=float(np.mean(hist)) if len(hist)>=1 else np.nan
        rolling_sd=float(np.std(hist,ddof=1)) if len(hist)>=2 else np.nan
        growth=float(np.log1p(current)-np.log1p(prev)) if np.isfinite(prev) else np.nan
        cv=float(rolling_sd/rolling_mean) if len(hist)>=2 and rolling_mean>0 else np.nan
        features.append({'state_ut':s,'origin_month':str(origin),'target_month':str(target),
                         'time_index':j+1,'current_count':current,'log_current':np.log1p(current),
                         'growth_log_1m':growth,'rolling_mean_3':rolling_mean,
                         'rolling_sd_3':rolling_sd,'rolling_cv_3':cv,
                         'recent_peak_3':max(hist),'actual_next':float(vals.iloc[j+1])})
df=pd.DataFrame(features)

numeric=['log_current','growth_log_1m','rolling_mean_3','rolling_sd_3','rolling_cv_3','time_index']
cat=['state_ut']
pre_lr=ColumnTransformer([
    ('num',Pipeline([('impute',SimpleImputer(strategy='median')),('scale',StandardScaler())]),numeric),
    ('cat',OneHotEncoder(handle_unknown='ignore'),cat)
])
pre_rf=ColumnTransformer([
    ('num',SimpleImputer(strategy='median'),numeric),
    ('cat',OneHotEncoder(handle_unknown='ignore'),cat)
])
models={
    'Linear regression':Pipeline([('prep',pre_lr),('model',LinearRegression())]),
    'Random forest':Pipeline([('prep',pre_rf),('model',RandomForestRegressor(n_estimators=400,max_depth=4,min_samples_leaf=3,max_features=0.8,random_state=42,n_jobs=-1))]),
}

def fit_predict(name, train, test):
    if name=='Naive last value':
        return test.current_count.to_numpy(dtype=float)
    m=models[name]
    m.fit(train[numeric+cat],np.log1p(train.actual_next))
    pred=np.expm1(m.predict(test[numeric+cat]))
    return np.maximum(pred,0)

def metrics(y,p):
    wape=float(np.abs(np.asarray(y)-np.asarray(p)).sum()/np.abs(np.asarray(y)).sum()) if np.abs(np.asarray(y)).sum()>0 else np.nan
    return {'MAE':float(mean_absolute_error(y,p)), 'RMSE':float(np.sqrt(mean_squared_error(y,p))), 'WAPE_pct':wape*100}

val_months=['2023-05','2023-06']
test_months=['2023-07','2023-08','2023-09']
model_names=['Naive last value','Linear regression','Random forest']
preds=[]
# Validation rolling-origin, each fit uses target months strictly earlier than forecast month.
for target_month in val_months:
    train=df[df.target_month<target_month]
    test=df[df.target_month.eq(target_month)].copy()
    for name in model_names:
        p=fit_predict(name,train,test)
        for (_,r),v in zip(test.iterrows(),p):
            preds.append({'split':'validation','model':name,'state_ut':r.state_ut,'origin_month':r.origin_month,
                          'target_month':r.target_month,'actual':r.actual_next,'prediction':float(v)})
# Choose model only from validation pooled RMSE.
val=pd.DataFrame([r for r in preds if r['split']=='validation'])
val_metrics=[]
for name,g in val.groupby('model'):
    val_metrics.append({'model':name,**metrics(g.actual,g.prediction),'n_forecasts':len(g)})
val_metrics_df=pd.DataFrame(val_metrics).sort_values(['RMSE','MAE'])
selected=val_metrics_df.iloc[0].model
# Final rolling-origin test, re-estimate with all data available before each target month.
for target_month in test_months:
    train=df[df.target_month<target_month]
    test=df[df.target_month.eq(target_month)].copy()
    for name in model_names:
        p=fit_predict(name,train,test)
        for (_,r),v in zip(test.iterrows(),p):
            preds.append({'split':'test','model':name,'state_ut':r.state_ut,'origin_month':r.origin_month,
                          'target_month':r.target_month,'actual':r.actual_next,'prediction':float(v)})
pred_df=pd.DataFrame(preds)
pred_df.to_csv(ROOT/'results/tables/rolling_origin_predictions.csv',index=False)

# Validation and final test metrics
metrics_rows=[]
for split in ['validation','test']:
    part=pred_df[pred_df.split.eq(split)]
    for name,g in part.groupby('model'):
        metrics_rows.append({'split':split,'model':name,**metrics(g.actual,g.prediction),'n_forecasts':len(g)})
metrics_df=pd.DataFrame(metrics_rows)
metrics_df.to_csv(ROOT/'results/tables/model_metrics.csv',index=False)

# Build frozen state-specific surge thresholds only from initial training target months Nov 2022-Apr 2023.
initial_train=df[df.target_month<='2023-04']
thresholds=initial_train.groupby('state_ut').actual_next.quantile(0.75).to_dict()
# The PPS is a separate decision/ranking layer; each component is converted to within-month percentile rank.
pps_rows=[]
for tm in test_months:
    g=pred_df[(pred_df.split=='test')&(pred_df.target_month==tm)&(pred_df.model==selected)].copy()
    for ix,r in g.iterrows():
        recent=pivot.loc[r.state_ut]
        j=[str(m) for m in months].index(str(pd.Period(r.origin_month,freq='M')))
        hist=[float(recent.iloc[k]) for k in range(max(0,j-2),j+1)]
        prev=float(recent.iloc[j-1]) if j>=1 else np.nan
        current=float(recent.iloc[j])
        growth=np.log1p(current)-np.log1p(prev) if np.isfinite(prev) else np.nan
        cv=float(np.std(hist,ddof=1)/np.mean(hist)) if len(hist)>=2 and np.mean(hist)>0 else np.nan
        peak=max(hist)
        pps_rows.append({'state_ut':r.state_ut,'target_month':tm,'actual':r.actual,
                         'forecast':r.prediction,'growth_component_raw':growth,
                         'volatility_component_raw':cv,
                         'peak_deviation_raw':(r.prediction/peak-1) if peak>0 else np.nan,
                         'recent_peak':peak,'surge_threshold':thresholds[r.state_ut],
                         'actual_surge':int(r.actual>thresholds[r.state_ut])})
pps=pd.DataFrame(pps_rows)
rank_names={'forecast':'forecast_rank','growth_component_raw':'growth_component_rank','volatility_component_raw':'volatility_component_rank','peak_deviation_raw':'peak_deviation_rank'}
for col,rank_col in rank_names.items():
    pps[rank_col] = pps.groupby('target_month')[col].rank(method='average',pct=True)
pps['PPS']=pps[[c for c in ['forecast_rank','growth_component_rank','volatility_component_rank','peak_deviation_rank']]].mean(axis=1)
pps['forecast_rank_only']=pps.groupby('target_month').forecast.rank(method='first',ascending=True)
pps['PPS_rank']=pps.groupby('target_month').PPS.rank(method='first',ascending=True)
pps.to_csv(ROOT/'results/tables/pps_test_rankings.csv',index=False)

# Top-k alert metrics by month and pooled macro averages.
alert_rows=[]
for tm,g in pps.groupby('target_month'):
    k=min(3,len(g))
    actual_high=int(g.actual_surge.sum())
    for rank_name,sortcol in [('Forecast-only','forecast'),('PPS','PPS')]:
        top=g.sort_values(sortcol,ascending=False).head(k)
        tp=int(top.actual_surge.sum())
        prec=tp/k if k else np.nan
        rec=tp/actual_high if actual_high else np.nan
        alert_rows.append({'target_month':tm,'ranking':rank_name,'k':k,'actual_surge_states':actual_high,
                           'true_positives_at_k':tp,'precision_at_k':prec,'recall_at_k':rec,
                           'hit_rate_at_k':int(tp>0),
                           'spearman_vs_actual':float(spearmanr(g[sortcol],g.actual).statistic)})
alert_df=pd.DataFrame(alert_rows)
alert_df.to_csv(ROOT/'results/tables/pps_alert_metrics_by_month.csv',index=False)
alert_summary=alert_df.groupby('ranking').agg(mean_precision_at_3=('precision_at_k','mean'),
       mean_recall_at_3=('recall_at_k','mean'),mean_hit_rate_at_3=('hit_rate_at_k','mean'),
       mean_spearman=('spearman_vs_actual','mean')).reset_index()
alert_summary.to_csv(ROOT/'results/tables/pps_alert_metrics_summary.csv',index=False)

# Threshold sensitivity: the state-specific surge threshold is varied using only the same initial training window.
sensitivity_rows=[]
for q in [0.65,0.70,0.75,0.80,0.85]:
    q_thresholds=initial_train.groupby('state_ut').actual_next.quantile(q).to_dict()
    q_data=pps.copy()
    q_data['surge_q']=q_data.apply(lambda z:int(z.actual>q_thresholds[z.state_ut]),axis=1)
    for tm,g in q_data.groupby('target_month'):
        k=min(3,len(g)); positives=int(g.surge_q.sum())
        for rank_name,sortcol in [('Forecast-only','forecast'),('PPS','PPS')]:
            top=g.nlargest(k,sortcol); tp=int(top.surge_q.sum())
            sensitivity_rows.append({'threshold_quantile':q,'target_month':tm,'ranking':rank_name,
                                     'actual_surges':positives,'precision_at_3':tp/k,
                                     'recall_at_3':tp/positives if positives else np.nan})
sensitivity=pd.DataFrame(sensitivity_rows)
sensitivity.to_csv(ROOT/'results/tables/pps_threshold_sensitivity.csv',index=False)
sensitivity.groupby(['threshold_quantile','ranking'])[['precision_at_3','recall_at_3']].mean().reset_index().to_csv(ROOT/'results/tables/pps_threshold_sensitivity_summary.csv',index=False)

# Save core dataset summary.
summary={
    'source': 'Rajya Sabha Unstarred Question No. 1507, answer date 2023-12-15, Annexure-I',
    'source_url': 'https://sansad.in/getFile/annex/262/AU1507.pdf?source=pqars',
    'period_start': '2022-10','period_end':'2023-09','months':12,'states_expected':36,
    'balanced_panel_states':len(complete_states),'complete_panel_rows':len(panel),
    'source_expected_cells':36*12,'numeric_cells':int(raw.txn_count.notna().sum()),
    'missing_cells':int(raw.txn_count.isna().sum()),
    'dash_cells':int(raw.source_cell_status.eq('dash_unreported').sum()),
    'blank_cells':int(raw.source_cell_status.eq('blank_cell').sum()),
    'missing_share':float(raw.txn_count.isna().mean()),
    'selected_model_by_validation_rmse':str(selected),
    'validation_model_metrics':val_metrics_df.to_dict(orient='records'),
    'test_model_metrics':metrics_df[metrics_df.split.eq('test')].to_dict(orient='records'),
    'pps_alert_metrics':alert_summary.to_dict(orient='records'),
    'surge_definition':'Actual next-month State/UT count above that State/UT\'s 75th percentile computed on target observations Nov-2022 through Apr-2023; frozen for test.',
    'PPS_definition':'Equal-weight mean of within-target-month percentile ranks for selected-model forecast level, recent log growth, 3-observation coefficient of variation, and forecast exceedance over recent 3-month maximum.'
}
# Concentration diagnostics for the final selected model on test predictions.
selected_test = pred_df[(pred_df.split=='test') & (pred_df.model==selected)].copy()
selected_test['abs_error'] = (selected_test.actual - selected_test.prediction).abs()
delhi_test = selected_test[selected_test.state_ut.eq('Delhi')]
summary['balanced_panel_top5'] = state_profile.head(5).to_dict(orient='records')
summary['delhi_share_of_test_actual_pct'] = float(100 * delhi_test.actual.sum() / selected_test.actual.sum())
summary['delhi_share_of_selected_model_test_absolute_error_pct'] = float(100 * delhi_test.abs_error.sum() / selected_test.abs_error.sum())
(ROOT/'results/tables/analysis_summary.json').write_text(json.dumps(summary,indent=2))
(ROOT/'results/tables/model_selection.txt').write_text(f'Selected from validation RMSE only: {selected}\n\n{val_metrics_df.to_string(index=False)}\n')

# Figures
plt.rcParams.update({'font.size':9,'axes.titlesize':11,'axes.labelsize':9,'figure.dpi':150})
fig,ax=plt.subplots(figsize=(7.3,3.3))
month_audit=pd.read_csv(ROOT/'results/tables/monthly_reconciliation_audit.csv')
ax.plot(pd.to_datetime(month_audit.month),month_audit.official_published_grand_total/1e3,marker='o',linewidth=2)
ax.set_title('Reported monthly inter-State ONORC transactions')
ax.set_ylabel('Transactions (thousands)'); ax.set_xlabel('Month')
ax.grid(True,alpha=.25); fig.autofmt_xdate(); fig.tight_layout()
fig.savefig(ROOT/'results/figures/national_monthly_interstate_trend.png',bbox_inches='tight'); plt.close(fig)

coverage=pd.read_csv(ROOT/'results/tables/state_coverage_audit.csv').sort_values('coverage_pct')
fig,ax=plt.subplots(figsize=(7.3,5.1))
ax.barh(coverage.state_ut,coverage.coverage_pct)
ax.set_title('Reported-cell coverage by State/UT (12 monthly observations)')
ax.set_xlabel('Reported numeric cells (%)'); ax.set_xlim(0,105); ax.grid(axis='x',alpha=.25)
fig.tight_layout(); fig.savefig(ROOT/'results/figures/state_month_coverage.png',bbox_inches='tight'); plt.close(fig)

fig,ax=plt.subplots(figsize=(7.3,4.0))
for s in complete_states:
    vals=pivot.loc[s]
    ax.plot(pd.to_datetime([str(m) for m in months]),vals.values,marker='o',linewidth=1,label=s)
ax.set_title('Monthly inter-State activity for 13 complete State/UT series')
ax.set_ylabel('Transactions'); ax.grid(True,alpha=.2)
ax.legend(ncol=3,fontsize=6,loc='upper left',bbox_to_anchor=(0,-.18))
fig.autofmt_xdate(); fig.tight_layout()
fig.savefig(ROOT/'results/figures/complete_state_series.png',bbox_inches='tight'); plt.close(fig)

# Model MAE comparison, final test
mt=metrics_df[metrics_df.split.eq('test')].sort_values('MAE')
fig,ax=plt.subplots(figsize=(6.5,3.4))
ax.bar(mt.model,mt.MAE)
ax.set_title('Rolling-origin test MAE by model (Jul-Sep 2023)')
ax.set_ylabel('MAE (transactions)'); ax.tick_params(axis='x',rotation=15); ax.grid(axis='y',alpha=.25)
fig.tight_layout(); fig.savefig(ROOT/'results/figures/test_model_mae.png',bbox_inches='tight'); plt.close(fig)

# Test predictions vs observed for selected model
sel=pred_df[(pred_df.split=='test')&(pred_df.model==selected)].copy()
fig,ax=plt.subplots(figsize=(5.8,5.0))
ax.scatter(sel.actual,sel.prediction,alpha=.8)
mn=min(sel.actual.min(),sel.prediction.min()); mx=max(sel.actual.max(),sel.prediction.max())
ax.plot([mn,mx],[mn,mx],linestyle='--',linewidth=1)
ax.set_title(f'Observed vs forecast: {selected}')
ax.set_xlabel('Observed next-month transactions'); ax.set_ylabel('Forecast transactions')
ax.grid(True,alpha=.25); fig.tight_layout()
fig.savefig(ROOT/'results/figures/selected_model_actual_vs_predicted.png',bbox_inches='tight'); plt.close(fig)

# PPS vs forecast-only precision @3
fig,ax=plt.subplots(figsize=(6.3,3.3))
for name,g in alert_df.groupby('ranking'):
    ax.plot(g.target_month,g.precision_at_k,marker='o',label=name)
ax.set_title('Top-3 surge precision: forecast-only vs PPS')
ax.set_ylabel('Precision@3'); ax.set_ylim(-.03,1.03); ax.set_xlabel('Target month')
ax.grid(True,alpha=.25); ax.legend(); fig.tight_layout()
fig.savefig(ROOT/'results/figures/pps_vs_forecast_precision.png',bbox_inches='tight'); plt.close(fig)

# Log-scale heatmap makes cross-State/UT differences visible without allowing Delhi's scale to flatten others.
heat=np.log1p(pivot.astype(float))
fig,ax=plt.subplots(figsize=(7.3,4.2))
im=ax.imshow(heat.values,aspect='auto',interpolation='nearest')
ax.set_yticks(range(len(heat.index))); ax.set_yticklabels(heat.index,fontsize=7)
ax.set_xticks(range(len(heat.columns))); ax.set_xticklabels([str(m) for m in heat.columns],rotation=45,ha='right',fontsize=7)
ax.set_title('Log-transformed monthly activity: 13 complete State/UT series')
cb=fig.colorbar(im,ax=ax); cb.set_label('log(1 + transactions)')
fig.tight_layout(); fig.savefig(ROOT/'results/figures/complete_panel_heatmap.png',bbox_inches='tight'); plt.close(fig)

print('complete states:',len(complete_states),complete_states)
print('training examples initial:',len(df[df.target_month<='2023-04']))
print('validation metrics:\n',val_metrics_df.to_string(index=False))
print('selected:',selected)
print('test metrics:\n',metrics_df[metrics_df.split.eq('test')].to_string(index=False))
print('alert summary:\n',alert_summary.to_string(index=False))
print('alert by month:\n',alert_df.to_string(index=False))
