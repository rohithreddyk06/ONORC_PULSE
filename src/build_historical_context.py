"""Build a separate national-level historical context series from Rajya Sabha Q1507 and Lok Sabha Q4505.

The 2019-2022 source is national-only. It is not merged with the State/UT model panel.
A six-month gap (Apr-Sep 2022) is retained explicitly.
"""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'data/reference'; FIG=ROOT/'results/figures'
OUT.mkdir(exist_ok=True,parents=True); FIG.mkdir(exist_ok=True,parents=True)
months=pd.period_range('2019-08','2022-03',freq='M')
values=[240,1195,1105,1326,648,574,734,594,351,378,510,1847,2358,3169,3577,3464,2908,3587,3946,5617,11899,11859,24116,59998,119578,225414,271833,217638,397178,433713,414633,239026]
assert len(months)==len(values)==32
old=pd.DataFrame({'month':months.astype(str),'inter_state_transactions':values,
                  'geographic_level':'National aggregate','source_question':'Lok Sabha Unstarred Question 4505',
                  'source_answer_date':'2022-03-30','source_pdf_page':5,
                  'source_url':'https://sansad.in/getFile/loksabhaquestions/annex/178/AU4505.pdf?source=pqals'})
# The final March 2022 figure is explicitly reported as on 24 March 2022.
old.loc[old.month.eq('2022-03'),'observation_note']='As on 24 March 2022 (partial month)'
old['observation_note']=old.get('observation_note',pd.Series(index=old.index,dtype=object)).fillna('Full month as presented in source')
old.to_csv(OUT/'national_interstate_monthly_2019-08_to_2022-03.csv',index=False)
# Aggregate latest State/UT monthly data to national sum for separate context segment.
audit=pd.read_csv(ROOT/'results/tables/monthly_reconciliation_audit.csv')
new=pd.DataFrame({'month':audit.month,'inter_state_transactions':audit.official_published_grand_total.astype(int),
                  'geographic_level':'National total (sum of 36 State/UT rows)',
                  'source_question':'Rajya Sabha Unstarred Question 1507',
                  'source_answer_date':'2023-12-15','source_pdf_page':'Annexure-I table pages 1-2',
                  'source_url':'https://sansad.in/getFile/annex/262/AU1507.pdf?source=pqars',
                  'observation_note':'Monthly grand total reconciled to transcribed State/UT values'})
context=pd.concat([old,new],ignore_index=True)
context['segment']=context.month.map(lambda m:'2019-08_to_2022-03' if m<='2022-03' else '2022-10_to_2023-09')
context.to_csv(OUT/'national_interstate_monthly_context_with_gap.csv',index=False)
# Validate the first source's reported total and the second source's individual month matches.
assert sum(values)==2465013, sum(values)
assert len(new)==12 and (audit.difference_vs_official_total==0).all()
# Figure deliberately plots two independent segments with no interpolated gap.
plt.rcParams.update({'font.size':9,'axes.titlesize':11,'axes.labelsize':9,'figure.dpi':170})
fig,ax=plt.subplots(figsize=(8,3.8))
for name,g in context.groupby('segment',sort=True):
    dt=pd.PeriodIndex(g.month,freq='M').to_timestamp()
    ax.plot(dt,g.inter_state_transactions,marker='o',markersize=3,linewidth=1.5,
            label='Aug 2019–Mar 2022 (national table)' if name.startswith('2019') else 'Oct 2022–Sep 2023 (sum of State/UT table)')
ax.axvspan(pd.Timestamp('2022-04-01'),pd.Timestamp('2022-09-30'),color='grey',alpha=.12,label='No comparable monthly observation located')
ax.set_title('Published monthly national inter-State ONORC transactions')
ax.set_ylabel('Inter-State transactions'); ax.set_xlabel('Month')
ax.grid(True,alpha=.25); ax.legend(fontsize=7,loc='upper left'); fig.autofmt_xdate(); fig.tight_layout()
fig.savefig(FIG/'national_historical_context_with_gap.png',bbox_inches='tight'); plt.close(fig)
print('Historical context:',len(old),'older national observations +',len(new),'later national aggregates; gap Apr-Sep 2022 kept.')
