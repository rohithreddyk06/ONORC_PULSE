"""Final-review robustness experiments for ONORC-PULSE.

All ranking scores use information available at the forecast origin. Surge
thresholds are frozen from the initial training targets only. This script
reproduces five equal-budget ranking comparisons, state-normalised error,
and a leave-Delhi-out model experiment.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "final_review"
OUT.mkdir(parents=True, exist_ok=True)

raw = pd.read_csv(ROOT / "data/processed/state_month_panel_2022-10_to_2023-09.csv")
raw["month"] = pd.PeriodIndex(raw["month"], freq="M")
state_counts = raw.groupby("state_ut").txn_count.count()
complete_states = state_counts[state_counts.eq(12)].index.tolist()
months = sorted(raw.month.unique())
wide = raw[raw.state_ut.isin(complete_states)].pivot(index="state_ut", columns="month", values="txn_count")

# One-step-ahead supervised rows. Every predictor is known at the origin.
rows=[]
for state in complete_states:
    vals=wide.loc[state]
    for j in range(len(months)-1):
        target=months[j+1]
        hist=vals.iloc[max(0,j-2):j+1].astype(float).to_numpy()
        current=float(vals.iloc[j])
        previous=float(vals.iloc[j-1]) if j >= 1 else np.nan
        mean=float(np.mean(hist))
        sd=float(np.std(hist, ddof=1)) if len(hist)>=2 else np.nan
        rows.append({
            "state_ut":state,"origin_month":str(months[j]),"target_month":str(target),
            "time_index":j+1,"current_count":current,"log_current":np.log1p(current),
            "growth_log_1m":np.log1p(current)-np.log1p(previous) if np.isfinite(previous) else np.nan,
            "rolling_mean_3":mean,"rolling_sd_3":sd,
            "rolling_cv_3":sd/mean if len(hist)>=2 and mean>0 else np.nan,
            "recent_peak_3":float(np.max(hist)),"actual_next":float(vals.iloc[j+1]),
        })
df=pd.DataFrame(rows)
initial_train=df[df.target_month <= "2023-04"].copy()
val_months=["2023-05","2023-06"]
test_months=["2023-07","2023-08","2023-09"]

numeric=["log_current","growth_log_1m","rolling_mean_3","rolling_sd_3","rolling_cv_3","time_index"]
cat=["state_ut"]

def make_models():
    pre_lr=ColumnTransformer([
        ("num",Pipeline([("impute",SimpleImputer(strategy="median")),("scale",StandardScaler())]),numeric),
        ("cat",OneHotEncoder(handle_unknown="ignore"),cat),
    ])
    pre_rf=ColumnTransformer([
        ("num",SimpleImputer(strategy="median"),numeric),
        ("cat",OneHotEncoder(handle_unknown="ignore"),cat),
    ])
    return {
        "Linear regression":Pipeline([("prep",pre_lr),("model",LinearRegression())]),
        "Random forest":Pipeline([("prep",pre_rf),("model",RandomForestRegressor(
            n_estimators=400,max_depth=4,min_samples_leaf=3,max_features=0.8,
            random_state=42,n_jobs=-1))]),
    }

def fit_predict(name, train, test, models):
    if name=="Naive last value":
        return test.current_count.to_numpy(float)
    model=models[name]
    model.fit(train[numeric+cat],np.log1p(train.actual_next))
    return np.maximum(0,np.expm1(model.predict(test[numeric+cat])))

def calc_metrics(y,p):
    y=np.asarray(y,float); p=np.asarray(p,float)
    den=np.abs(y).sum()
    return {"MAE":float(mean_absolute_error(y,p)),
            "RMSE":float(np.sqrt(mean_squared_error(y,p))),
            "WAPE_pct":float(100*np.abs(y-p).sum()/den) if den else np.nan}

def evaluate_panel(excluded_states=()):
    eligible=[s for s in complete_states if s not in excluded_states]
    d=df[df.state_ut.isin(eligible)].copy()
    models=make_models(); names=["Naive last value","Linear regression","Random forest"]
    val_pred=[]
    for tm in val_months:
        tr=d[d.target_month<tm]; te=d[d.target_month.eq(tm)].copy()
        for name in names:
            preds=fit_predict(name,tr,te,models)
            for (_,r),pred in zip(te.iterrows(),preds):
                val_pred.append({"model":name,"state_ut":r.state_ut,"target_month":tm,
                                 "actual":r.actual_next,"prediction":float(pred)})
    val=pd.DataFrame(val_pred)
    vmetrics=[]
    for name,g in val.groupby("model"):
        vmetrics.append({"model":name,**calc_metrics(g.actual,g.prediction),"n":len(g)})
    vm=pd.DataFrame(vmetrics).sort_values(["RMSE","MAE"])
    selected=vm.iloc[0].model
    test_pred=[]
    for tm in test_months:
        tr=d[d.target_month<tm]; te=d[d.target_month.eq(tm)].copy()
        for name in names:
            preds=fit_predict(name,tr,te,models)
            for (_,r),pred in zip(te.iterrows(),preds):
                test_pred.append({"model":name,"state_ut":r.state_ut,"origin_month":r.origin_month,
                                  "target_month":tm,"actual":r.actual_next,"prediction":float(pred)})
    test=pd.DataFrame(test_pred)
    tmets=[]
    for name,g in test.groupby("model"):
        tmets.append({"model":name,**calc_metrics(g.actual,g.prediction),"n":len(g)})
    tm=pd.DataFrame(tmets).sort_values(["MAE","RMSE"])
    # state-normalised errors: per-State/UT MAE divided by its initial-training
    # mean count; macro average gives each State/UT equal weight.
    selected_test=test[test.model.eq(selected)].copy()
    norm_rows=[]
    for state,g in selected_test.groupby("state_ut"):
        baseline=initial_train[initial_train.state_ut.eq(state)].actual_next.mean()
        mae=float(mean_absolute_error(g.actual,g.prediction))
        norm_rows.append({"state_ut":state,"n_test_months":len(g),"mean_training_count":float(baseline),
                          "test_mae":mae,"normalised_mae_pct":100*mae/baseline if baseline>0 else np.nan,
                          "test_wape_pct":100*np.abs(g.actual-g.prediction).sum()/np.abs(g.actual).sum() if np.abs(g.actual).sum()>0 else np.nan})
    norm=pd.DataFrame(norm_rows)
    # All-state score, macro normalised and macro State WAPE.
    macro={"panel":"all_13_complete_states","selected_model":selected,
           "macro_state_normalised_mae_pct":float(norm.normalised_mae_pct.mean()),
           "macro_state_wape_pct":float(norm.test_wape_pct.mean()),
           "macro_state_mae":float(norm.test_mae.mean()),"states":len(norm)}
    return selected,vm,tm,test,norm,macro

# Main 13-State panel
selected,val_metrics,test_metrics,predictions,state_norm,macro = evaluate_panel()
val_metrics.to_csv(OUT/"validation_model_metrics.csv",index=False)
test_metrics.to_csv(OUT/"test_model_metrics.csv",index=False)
predictions.to_csv(OUT/"all_model_test_predictions.csv",index=False)
state_norm.to_csv(OUT/"state_normalised_errors_by_state.csv",index=False)
pd.DataFrame([macro]).to_csv(OUT/"state_normalised_error_summary.csv",index=False)

def state_error_tables(pred_frame, panel_states, initial_train_frame, prefix):
    per_state=[]
    for model_name, mg in pred_frame.groupby("model"):
        for state, sg in mg.groupby("state_ut"):
            base=float(initial_train_frame[initial_train_frame.state_ut.eq(state)].actual_next.mean())
            mae=float(mean_absolute_error(sg.actual,sg.prediction))
            wape=float(100*np.abs(sg.actual-sg.prediction).sum()/np.abs(sg.actual).sum()) if np.abs(sg.actual).sum()>0 else np.nan
            per_state.append({"model":model_name,"state_ut":state,"n_test_months":len(sg),
                              "training_mean_count":base,"test_mae":mae,
                              "normalised_mae_pct":100*mae/base if base>0 else np.nan,
                              "state_wape_pct":wape})
    detail=pd.DataFrame(per_state)
    detail.to_csv(OUT/f"{prefix}_state_normalised_errors_by_model.csv",index=False)
    summary=detail.groupby("model").agg(macro_state_normalised_mae_pct=("normalised_mae_pct","mean"),
                  macro_state_wape_pct=("state_wape_pct","mean"),macro_state_mae=("test_mae","mean"),
                  n_states=("state_ut","nunique")).reset_index()
    summary.to_csv(OUT/f"{prefix}_state_normalised_error_summary_by_model.csv",index=False)
    return detail,summary

all_state_err,all_state_err_summary=state_error_tables(
    predictions,predictions.state_ut.unique(),initial_train,"full_panel")

# Build ranking scores from selected-model forecasts and past-only features.
sel=predictions[predictions.model.eq(selected)].copy()
thresholds=initial_train.groupby("state_ut").actual_next.quantile(0.75).to_dict()
training_log=initial_train.assign(log_target=np.log1p(initial_train.actual_next)).groupby("state_ut").log_target.agg(["mean","std"])
rank_rows=[]
for _,r in sel.iterrows():
    state=r.state_ut
    hist=wide.loc[state]
    origin=pd.Period(r.origin_month,freq="M")
    j=months.index(origin)
    recent=hist.iloc[max(0,j-2):j+1].astype(float).to_numpy()
    prior3=recent[-3:]
    current=float(recent[-1]); prev=float(recent[-2]) if len(recent)>=2 else np.nan
    growth=float(np.log1p(current)-np.log1p(prev)) if np.isfinite(prev) else 0.0
    volatility=float(np.std(prior3,ddof=1)/np.mean(prior3)) if len(prior3)>=2 and np.mean(prior3)>0 else 0.0
    peak=float(np.max(prior3))
    peak_dev=float(r.prediction/peak-1) if peak>0 else 0.0
    # Prior-exceedance count over the three observations available at origin.
    prior_exc=int(np.sum(prior3 > thresholds[state]))
    # State-relative forecast z-score: standardise log forecast against the
    # State/UT's initial six training target observations only.
    mu=float(training_log.loc[state,"mean"])
    sd=float(training_log.loc[state,"std"])
    z=float((np.log1p(r.prediction)-mu)/sd) if np.isfinite(sd) and sd>0 else 0.0
    rank_rows.append({"state_ut":state,"target_month":r.target_month,"actual":r.actual,
                      "forecast":r.prediction,"surge_threshold":thresholds[state],
                      "actual_surge":int(r.actual>thresholds[state]),
                      "forecast_score":float(r.prediction),"prior_exceedance_score":prior_exc,
                      "growth_only_score":growth,"state_relative_z_forecast":z,
                      "growth_raw":growth,"volatility_raw":volatility,"peak_deviation_raw":peak_dev})
ranks=pd.DataFrame(rank_rows)
score_cols={"Forecast-only":"forecast_score","Prior-exceedance":"prior_exceedance_score",
            "Growth-only":"growth_only_score","State-relative z-forecast":"state_relative_z_forecast"}
for tm,gidx in ranks.groupby("target_month").groups.items():
    ix=list(gidx)
    for name,col in score_cols.items():
        ranks.loc[ix,name.replace("-","_").replace(" ","_").lower()+"_rank_score"] = ranks.loc[ix,col].rank(pct=True,method="average")
    for col in ["forecast_score","growth_only_score","volatility_raw","peak_deviation_raw"]:
        ranks.loc[ix,col+"_pct"] = ranks.loc[ix,col].rank(pct=True,method="average")
ranks["PPS_score"]=ranks[["forecast_score_pct","growth_only_score_pct","volatility_raw_pct","peak_deviation_raw_pct"]].mean(axis=1)
ranks.to_csv(OUT/"ranking_scores_all_test_months.csv",index=False)

# Actual top-three picks and month-specific metrics for all five methods.
ranking_cols={"Forecast-only":"forecast_score","Prior-exceedance":"prior_exceedance_score",
              "Growth-only":"growth_only_score","State-relative z-forecast":"state_relative_z_forecast",
              "PPS":"PPS_score"}
monthly=[]; picks=[]
for tm,g in ranks.groupby("target_month",sort=True):
    n=len(g); k=min(3,n); positives=int(g.actual_surge.sum())
    for label,col in ranking_cols.items():
        top=g.sort_values([col,"state_ut"],ascending=[False,True]).head(k)
        tp=int(top.actual_surge.sum())
        rho=spearmanr(g[col],g.actual).statistic
        monthly.append({"target_month":tm,"ranking_method":label,"k":k,"test_states":n,
                       "actual_surge_states":positives,"true_positives_at_3":tp,
                       "precision_at_3":tp/k,"recall_at_3":tp/positives if positives else np.nan,
                       "hit_rate_at_3":int(tp>0),"spearman_vs_actual_count":float(rho)})
        for rank,(idx,row) in enumerate(top.iterrows(),start=1):
            picks.append({"target_month":tm,"ranking_method":label,"rank":rank,
                          "selected_state_ut":row.state_ut,"actual_count":row.actual,
                          "forecast_count":row.forecast,"surge_threshold":row.surge_threshold,
                          "actual_surge":row.actual_surge,"ranking_score":row[col]})
monthly_df=pd.DataFrame(monthly); picks_df=pd.DataFrame(picks)
monthly_df.to_csv(OUT/"ranking_metrics_by_month.csv",index=False)
picks_df.to_csv(OUT/"top3_selected_units_by_month.csv",index=False)
summary=monthly_df.groupby("ranking_method").agg(
    mean_precision_at_3=("precision_at_3","mean"),mean_recall_at_3=("recall_at_3","mean"),
    mean_hit_rate_at_3=("hit_rate_at_3","mean"),mean_spearman=("spearman_vs_actual_count","mean")).reset_index()
summary.to_csv(OUT/"ranking_metrics_summary.csv",index=False)

# Leave-Delhi-out re-fit and evaluation: Delhi excluded from training, validation,
# test, surge thresholds and ranking population.
sel_no_delhi,val_nd,test_nd,pred_nd,norm_nd,macro_nd=evaluate_panel(excluded_states=("Delhi",))
val_nd.to_csv(OUT/"leave_delhi_out_validation_metrics.csv",index=False)
test_nd.to_csv(OUT/"leave_delhi_out_test_metrics.csv",index=False)
pred_nd.to_csv(OUT/"leave_delhi_out_predictions.csv",index=False)
norm_nd.to_csv(OUT/"leave_delhi_out_state_normalised_errors.csv",index=False)
pd.DataFrame([macro_nd]).to_csv(OUT/"leave_delhi_out_error_summary.csv",index=False)
initial_train_nd=initial_train[initial_train.state_ut.ne("Delhi")]
nd_state_err,nd_state_err_summary=state_error_tables(
    pred_nd,pred_nd.state_ut.unique(),initial_train_nd,"leave_delhi_out")

# Pairwise comparisons, small-sample warning and machine-readable metadata.
meta={"selected_model_full_panel":selected,"selected_model_leave_delhi_out":sel_no_delhi,
      "n_complete_states":len(complete_states),"test_months":test_months,
      "ranking_methods":list(ranking_cols.keys()),"top_k":3,
      "full_panel_state_normalised_error_summary":all_state_err_summary.to_dict(orient="records"),
      "leave_delhi_out_state_normalised_error_summary":nd_state_err_summary.to_dict(orient="records"),
      "surge_threshold":"Per-State/UT 75th percentile of initial training target observations through Apr-2023; frozen before test.",
      "prior_exceedance":"Count among the latest up-to-three observed pre-forecast months exceeding the frozen State-specific threshold.",
      "growth_only":"One-month log growth at the forecast origin.",
      "state_relative":"Z-score of log1p selected forecast relative to the State/UT's initial training target log-count mean and SD.",
      "pps":"Equal-weight mean of within-test-month percentile ranks of selected forecast, one-month log growth, up-to-three-month CV, and forecast deviation from recent up-to-three-month maximum.",
      "state_normalised_error":"Macro average across States/UTs of each State's test MAE divided by that State's mean initial-training target count; also reports macro State WAPE.",
      "caveat":"Three test months; rankings are exploratory and repeated States across months are not independent units."}
(OUT/"final_robustness_metadata.json").write_text(json.dumps(meta,indent=2))
print("Selected full panel:",selected)
print("Test metrics:\n",test_metrics.to_string(index=False))
print("State normalised summary:\n",pd.DataFrame([macro]).to_string(index=False))
print("Ranking summary:\n",summary.to_string(index=False))
print("Monthly rankings:\n",monthly_df.to_string(index=False))
print("Top 3 picks:\n",picks_df.to_string(index=False))
print("Leave-Delhi-out selected:",sel_no_delhi)
print("Leave-Delhi-out test:\n",test_nd.to_string(index=False))
print("Leave-Delhi-out summary:\n",pd.DataFrame([macro_nd]).to_string(index=False))
