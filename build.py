import pandas as pd, numpy as np
d=pd.read_pickle('d.pkl')
d=d[d.interaction_date.notna()].copy()
for c in ['housing_insecurity_label','flag_homeless','flag_eviction_risk','flag_utility_crisis','flag_housing_unstable']: d[c]=d[c].astype(int)
d['household_size']=pd.to_numeric(d.household_size,errors='coerce')
for c in ['income_lower','income_upper','poverty_level','alice_level','age']: d[c]=pd.to_numeric(d[c],errors='coerce')
d['need']=d.identified_need.astype(str).str.replace('&amp;','&')
d['n_housing']=(d.need=='Housing & Shelter').astype(int)
d['n_util']=(d.need=='Utilities').astype(int)
d['n_food']=(d.need=='Food').astype(int)
d['n_other']=(~d.need.isin(['Housing & Shelter','Utilities','Food'])).astype(int)
d['score']=pd.to_numeric(d.housing_insecurity_score,errors='coerce')
agg=d.groupby('interaction_id',observed=True).agg(
  client_id=('client_id','first'),date=('interaction_date','first'),county=('county','first'),region=('region','first'),
  hh=('household_size','first'),inc_lo=('income_lower','first'),inc_hi=('income_upper','first'),pov_lvl=('poverty_level','first'),
  alice=('alice_level','first'),poverty=('poverty','first'),age=('age','first'),gender=('gender','first'),veteran=('veteran_status','first'),
  nref=('referral_id','size'),lab=('housing_insecurity_label','max'),homeless=('flag_homeless','max'),evict=('flag_eviction_risk','max'),
  unstable=('flag_housing_unstable','max'),utilc=('flag_utility_crisis','max'),n_housing=('n_housing','max'),n_util=('n_util','max'),
  n_food=('n_food','max'),n_other=('n_other','max'),score=('score','max')).reset_index()
agg=agg.sort_values(['client_id','date','interaction_id']).reset_index(drop=True)
agg['t']=(agg.date-pd.Timestamp('2023-09-01')).dt.total_seconds()/86400
g=agg.groupby('client_id')
agg['k']=g.cumcount()                       # prior interactions
agg['prior_crisis']=g['lab'].cumsum()-agg['lab']
agg['first_t']=g['t'].transform('min')
agg['days_since_first']=agg.t-agg.first_t
agg['days_since_last']=agg.t-g['t'].shift(1)
agg['days_since_last']=agg['days_since_last'].fillna(-1)
# next crisis time strictly later
ct=np.where(agg.lab==1,agg.t,np.inf)
s=pd.Series(ct)
rev=s[::-1].groupby(agg.client_id[::-1].values).cummin()[::-1]
nxt=rev.groupby(agg.client_id.values).shift(-1).fillna(np.inf).values
agg['gap_next']=nxt-agg.t.values
# next interaction at all (for contact diagnostics)
agg['T_end']=(pd.Timestamp('2026-06-06 01:17:10')-pd.Timestamp('2023-09-01')).total_seconds()/86400
H=[30,60,90,180,365]
for h in H:
    agg[f'y{h}']=((agg.gap_next>0)&(agg.gap_next<=h)).astype(int)
    agg[f'ok{h}']=(agg.t+h<=agg.T_end).astype(int)
agg['ever_crisis']=((agg.prior_crisis+agg.lab)>0).astype(int)
agg['inc_pov']=agg.inc_hi/agg.pov_lvl.replace(0,np.nan)
agg['inc_alice']=agg.inc_hi/agg.alice.replace(0,np.nan)
agg['month']=agg.date.dt.month
agg.to_pickle('agg.pkl')
print(agg.shape, agg.client_id.nunique(), agg.date.min(), agg.date.max())
print(agg[[f'y{h}' for h in H]].mean().round(4).to_dict())
for h in H: print(h, agg[agg[f'ok{h}']==1][f'y{h}'].mean().round(4), agg[f'ok{h}'].sum())
print(agg[['hh','inc_hi','inc_pov','inc_alice','alice','pov_lvl']].describe().T)
print(agg.date.dt.to_period('M').value_counts().sort_index().to_string())
