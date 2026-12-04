"""Second-pass, cell-level transcription audit against the official Annexure-I table.

The expected values below are keyed separately from the primary raw CSV using
line-rendered official table content. A second reviewer from the student team
should still visually verify this export against the PDF source before final
submission; matching two digital extracts does not replace human sign-off.
"""
from pathlib import Path
import pandas as pd
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/'data/raw/rajya_sabha_2023_annexure1_state_month_raw.csv'
OUT=ROOT/'data/audit'
OUT.mkdir(parents=True,exist_ok=True)
months=['2022-10','2022-11','2022-12','2023-01','2023-02','2023-03','2023-04','2023-05','2023-06','2023-07','2023-08','2023-09']
# Second keyed transcription from the official Annexure-I table (the primary
# raw CSV was assembled separately). Use '-' and '' as distinct source marks.
source={
'Andaman and Nicobar Islands':['-','14','17','15','19','9','-','-','-','9','-','17'],
'Andhra Pradesh':['36','31','56','158','133','158','1','2','2','-','-','-'],
'Arunachal Pradesh':['-','-','-','2','13','30','-','-','-','-','-','-'],
'Assam':['-','-','-','-','-','-','-','-','-','-','6','4'],
'Bihar':['1,653','4,380','598','2,143','3,216','3,517','-','-','-','-','-','-'],
'Chandigarh':['30','34','25','7','9','3','','','','','',''],
'Chhattisgarh':['70','404','658','4','6','132','-','3','67','-','-','-'],
'Dadra and Nagar Haveli and Daman and Diu':['5,881','7,913','9,039','4,761','6,334','5,016','4,305','4,171','4,639','5,502','6,368','6,291'],
'Delhi':['3,22,669','3,12,226','3,40,973','3,09,888','2,85,109','3,40,311','2,20,305','2,06,447','2,20,024','3,24,134','3,79,575','3,71,154'],
'Goa':['312','592','665','786','756','738','548','246','498','648','721','723'],
'Gujarat':['15,825','14,133','23,012','15,994','16,545','16,516','8,068','8,845','8,145','8,607','9,470','10,835'],
'Haryana':['55,292','71,440','76,892','48,178','50,477','48,718','40,357','40,251','45,959','49,393','56,258','60,622'],
'Himachal Pradesh':['5,032','6,088','6,459','4,224','3,924','3,008','10,900','12,532','13,903','15,706','-','-'],
'Jammu and Kashmir':['2,307','1,862','1,968','954','747','1,072','1,226','3,153','3,807','9,978','6,399','4,548'],
'Jharkhand':['1,014','1,407','1,355','1,563','1,297','1,081','897','882','995','1,172','622','1,058'],
'Karnataka':['1,412','1,642','1,755','1,865','1,764','1,774','4','-','-','-','-','-'],
'Kerala':['2,025','2,286','2,331','1,368','1,565','1,734','778','846','782','1,156','1,368','1,684'],
'Ladakh':['-','-','-','1','7','16','-','-','42','-','-','36'],
'Lakshadweep':['-','-','-','-','-','-','-','-','-','-','-','-'],
'Madhya Pradesh':['1,370','2,250','2,925','2,309','1,766','2,574','1,823','915','1,591','2,562','3,119','2,785'],
'Maharashtra':['17,695','24,671','32,496','21,223','21,222','23,075','21,153','18,524','-','1,093','30,229','32,719'],
'Manipur':['-','-','-','-','-','-','-','','','','',''],
'Meghalaya':['5','6','8','6','6','8','-','-','-','-','17','17'],
'Mizoram':['-','-','-','-','3','-','-','-','30','66','41','-'],
'Nagaland':['-','4','-','-','4','8','-','-','-','-','-','-'],
'Odisha':['32','24','31','136','17','103','61','90','81','102','10','43'],
'Puducherry':['76','160','99','-','-','-','','','','','',''],
'Punjab':['978','21','-','1,551','2,525','2,968','1,409','','','378','1',''],
'Rajasthan':['3,972','6,909','9,143','3,644','4,275','5,857','-','-','-','-','-','-'],
'Sikkim':['39','92','96','41','53','68','66','59','71','73','76','79'],
'Tamil Nadu':['466','624','589','24','281','248','431','429','405','381','320','356'],
'Telangana':['469','489','1,126','301','340','225','1,386','1,198','1,533','-','-','-'],
'Tripura':['14','1,092','1,552','1,764','1,890','1,647','-','9','12','27','13','16'],
'Uttar Pradesh':['-','139','-','5,851','4,720','4,160','-','-','-','-','-','-'],
'Uttarakhand':['4,702','5,310','5,548','4,222','4,051','3,950','4,896','5,647','6,616','7,346','8,138','7,905'],
'West Bengal':['227','760','1,451','-','19','20','754','690','692','878','1,026','426'],
}
raw=pd.read_csv(RAW,dtype={'txn_count_raw':str})
raw['month']=raw.month.astype(str)
if len(source)!=36: raise AssertionError(f'Expected 36 states in second transcription; got {len(source)}')
rows=[]
for r_idx,(state,vals) in enumerate(source.items(),start=1):
    if len(vals)!=12: raise AssertionError((state,len(vals)))
    for c_idx,(month,val) in enumerate(zip(months,vals),start=2):
        page='Annexure-I table page 1' if r_idx<=18 else 'Annexure-I table page 2'
        rows.append({'state_ut':state,'month':month,'secondary_transcription_raw':val,
                     'annexure_table_row':r_idx,'annexure_table_column':c_idx,
                     'source_location':f'{page}; row {r_idx}; column {c_idx} ({month})',
                     'source_url':'https://sansad.in/getFile/annex/262/AU1507.pdf?source=pqars'})
secondary=pd.DataFrame(rows)
secondary.to_csv(OUT/'secondary_source_transcription.csv',index=False)
# Compare preserving the source distinction among numeric/dash/blank.
merged=raw.merge(secondary,on=['state_ut','month'],how='outer',indicator=True,validate='one_to_one')
def norm(x):
    if pd.isna(x): return ''
    return str(x).replace(',','').strip()
merged['primary_norm']=merged.txn_count_raw.map(norm)
merged['secondary_norm']=merged.secondary_transcription_raw.map(norm)
merged['match']=merged.primary_norm.eq(merged.secondary_norm) & merged._merge.eq('both')
merged['discrepancy_type']=np.where(merged._merge.ne('both'),'row_or_cell_missing',np.where(merged.match,'match','value_or_missing_status_mismatch'))
merged.to_csv(OUT/'transcription_cell_comparison.csv',index=False)
summary={'primary_cell_count':len(raw),'secondary_cell_count':len(secondary),
         'matched_cells':int(merged.match.sum()),'mismatched_cells':int((~merged.match).sum()),
         'status':'PASS' if merged.match.all() and len(raw)==432 else 'REVIEW_REQUIRED',
         'method':'Second keyed transcription from official Annexure-I parsed table; cell-by-cell exact comparison after removing numeric thousands separators.',
         'caveat':'This is a digital second-pass transcription check, not independent human sign-off. A team member should visually verify the CSV/source locations against the PDF before final submission.'}
(OUT/'transcription_check_summary.json').write_text(__import__('json').dumps(summary,indent=2))
print(summary)
if not merged.match.all():
    print(merged.loc[~merged.match,['state_ut','month','txn_count_raw','secondary_transcription_raw','source_location']].to_string(index=False))
