from pathlib import Path
import pandas as pd
import numpy as np

OUT = Path(__file__).resolve().parents[1]
months = pd.period_range('2022-10', '2023-09', freq='M').astype(str).tolist()
# Values transcribed from Government of India, Rajya Sabha UQ 1507,
# answered 15-Dec-2023, Annexure-I. '-' and blank cells are retained as
# unreported, not silently converted to zero.
raw = {
'Andaman and Nicobar Islands': ['-','14','17','15','19','9','-','-','-','9','-','17'],
'Andhra Pradesh': ['36','31','56','158','133','158','1','2','2','-','-','-'],
'Arunachal Pradesh': ['-','-','-','2','13','30','-','-','-','-','-','-'],
'Assam': ['-','-','-','-','-','-','-','-','-','-','6','4'],
'Bihar': ['1653','4380','598','2143','3216','3517','-','-','-','-','-','-'],
'Chandigarh': ['30','34','25','7','9','3','','','','','',''],
'Chhattisgarh': ['70','404','658','4','6','132','-','3','67','-','-','-'],
'Dadra and Nagar Haveli and Daman and Diu': ['5881','7913','9039','4761','6334','5016','4305','4171','4639','5502','6368','6291'],
'Delhi': ['322669','312226','340973','309888','285109','340311','220305','206447','220024','324134','379575','371154'],
'Goa': ['312','592','665','786','756','738','548','246','498','648','721','723'],
'Gujarat': ['15825','14133','23012','15994','16545','16516','8068','8845','8145','8607','9470','10835'],
'Haryana': ['55292','71440','76892','48178','50477','48718','40357','40251','45959','49393','56258','60622'],
'Himachal Pradesh': ['5032','6088','6459','4224','3924','3008','10900','12532','13903','15706','-','-'],
'Jammu and Kashmir': ['2307','1862','1968','954','747','1072','1226','3153','3807','9978','6399','4548'],
'Jharkhand': ['1014','1407','1355','1563','1297','1081','897','882','995','1172','622','1058'],
'Karnataka': ['1412','1642','1755','1865','1764','1774','4','-','-','-','-','-'],
'Kerala': ['2025','2286','2331','1368','1565','1734','778','846','782','1156','1368','1684'],
'Ladakh': ['-','-','-','1','7','16','-','-','42','-','-','36'],
'Lakshadweep': ['-','-','-','-','-','-','-','-','-','-','-','-'],
'Madhya Pradesh': ['1370','2250','2925','2309','1766','2574','1823','915','1591','2562','3119','2785'],
'Maharashtra': ['17695','24671','32496','21223','21222','23075','21153','18524','-','1093','30229','32719'],
'Manipur': ['-','-','-','-','-','-','-','','','','',''],
'Meghalaya': ['5','6','8','6','6','8','-','-','-','-','17','17'],
'Mizoram': ['-','-','-','-','3','-','-','-','30','66','41','-'],
'Nagaland': ['-','4','-','-','4','8','-','-','-','-','-','-'],
'Odisha': ['32','24','31','136','17','103','61','90','81','102','10','43'],
'Puducherry': ['76','160','99','-','-','-','','','','','',''],
'Punjab': ['978','21','-','1551','2525','2968','1409','','','378','1',''],
'Rajasthan': ['3972','6909','9143','3644','4275','5857','-','-','-','-','-','-'],
'Sikkim': ['39','92','96','41','53','68','66','59','71','73','76','79'],
'Tamil Nadu': ['466','624','589','24','281','248','431','429','405','381','320','356'],
'Telangana': ['469','489','1126','301','340','225','1386','1198','1533','-','-','-'],
'Tripura': ['14','1092','1552','1764','1890','1647','-','9','12','27','13','16'],
'Uttar Pradesh': ['-','139','-','5851','4720','4160','-','-','-','-','-','-'],
'Uttarakhand': ['4702','5310','5548','4222','4051','3950','4896','5647','6616','7346','8138','7905'],
'West Bengal': ['227','760','1451','-','19','20','754','690','692','878','1026','426'],
}
rows=[]
for state, vals in raw.items():
    if len(vals)!=12: raise ValueError((state,len(vals)))
    for month, v in zip(months, vals):
        clean = pd.to_numeric(v.replace(',',''), errors='coerce') if v not in ('','-') else np.nan
        rows.append({'state_ut':state,'month':month,'month_start':pd.Period(month).to_timestamp(),
                     'txn_count_raw':v,'txn_count':clean,
                     'source_cell_status':'reported_numeric' if pd.notna(clean) else ('dash_unreported' if v=='-' else 'blank_cell')})
panel = pd.DataFrame(rows)
panel.to_csv(OUT/'data/raw/rajya_sabha_2023_annexure1_state_month_raw.csv', index=False)
panel.to_csv(OUT/'data/processed/state_month_panel_2022-10_to_2023-09.csv', index=False)

# Exact source-reported national monthly totals from Annexure-I (cross-check only).
source_totals=[443603,467003,520867,432983,413093,468744,319368,304939,309894,429211,503777,501318]
summary=[]
for m, reported in zip(months,source_totals):
    d=panel[panel.month.eq(m)]
    observed=d.txn_count.sum(min_count=1)
    summary.append({'month':m,'expected_state_rows':len(d),'reported_numeric_rows':int(d.txn_count.notna().sum()),
                    'dash_cells':int(d.source_cell_status.eq('dash_unreported').sum()),
                    'blank_cells':int(d.source_cell_status.eq('blank_cell').sum()),
                    'sum_of_reported_state_values':observed,
                    'official_published_grand_total':reported,
                    'difference_vs_official_total':observed-reported if pd.notna(observed) else np.nan})
monthly_audit=pd.DataFrame(summary)
if not (monthly_audit.difference_vs_official_total.fillna(0)==0).all():
    raise AssertionError('At least one state-wise monthly sum does not match the published grand total; review the transcription before modelling.')
monthly_audit.to_csv(OUT/'results/tables/monthly_reconciliation_audit.csv',index=False)

state_audit=panel.groupby('state_ut').agg(expected_months=('month','size'),reported_months=('txn_count','count'),
    dash_cells=('source_cell_status',lambda x:(x=='dash_unreported').sum()),
    blank_cells=('source_cell_status',lambda x:(x=='blank_cell').sum()),
    min_reported=('txn_count','min'),max_reported=('txn_count','max'),
    total_reported=('txn_count','sum')).reset_index()
state_audit['coverage_pct']=100*state_audit.reported_months/state_audit.expected_months
state_audit.to_csv(OUT/'results/tables/state_coverage_audit.csv',index=False)
balanced_states=state_audit.loc[state_audit.reported_months.eq(12),'state_ut'].tolist()
panel[panel.state_ut.isin(balanced_states)].to_csv(OUT/'data/processed/balanced_panel_13_states.csv',index=False)

print('states',len(raw),'rows',len(panel),'numeric',panel.txn_count.notna().sum(),'missing',panel.txn_count.isna().sum())
print('status',panel.source_cell_status.value_counts().to_dict())
print('\nReconciliation:')
print(monthly_audit.to_string(index=False))
print('\nCoverage sorted:')
print(state_audit.sort_values('coverage_pct').to_string(index=False))
