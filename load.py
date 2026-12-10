import pandas as pd, numpy as np
use=['interaction_id','client_id','referral_id','agency_id','interaction_date','year','month','county','zip_code','region','household_size','age','gender','veteran_status','employment_status','income_lower','income_upper','poverty_level','poverty','alice_level','residence_type','taxonomy_name','taxonomy_code','identified_need','housing_insecurity_score','housing_insecurity_label','flag_homeless','flag_eviction_risk','flag_utility_crisis','flag_housing_unstable','flag_housing_service_need','flag_poverty_risk']
parts=[]
for c in pd.read_csv('/home/sandbox/housing_insecurity_dataset.csv',usecols=use,chunksize=250000,low_memory=False):
    c['interaction_date']=pd.to_datetime(c['interaction_date'],errors='coerce')
    for k in ['county','region','gender','veteran_status','employment_status','residence_type','taxonomy_name','taxonomy_code','identified_need','poverty']:
        c[k]=c[k].astype('category')
    parts.append(c)
d=pd.concat(parts,ignore_index=True)
for k in ['county','region','gender','veteran_status','employment_status','residence_type','taxonomy_name','taxonomy_code','identified_need','poverty']:
    d[k]=d[k].astype(str).astype('category')
d.to_pickle('/home/sandbox/ind/d.pkl')
print(d.shape, d.memory_usage(deep=True).sum()/1e6)
print(d.interaction_date.min(), d.interaction_date.max(), d.interaction_date.isna().sum())
