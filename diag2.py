import pandas as pd, numpy as np, json, warnings
warnings.filterwarnings('ignore')
from sklearn.metrics import roc_auc_score
a=pd.read_pickle('agg.pkl')
C=(pd.Timestamp('2025-01-01')-pd.Timestamp('2023-09-01')).days
h=90; y='y90'
te=a[(a.ok90==1)&(a.t>=C)&(a.k==0)].copy()
te['r']=te.region.astype(str)
for c in ['hh','inc_hi','inc_pov','inc_alice','alice','pov_lvl','nref','n_housing','n_util','n_food','n_other','homeless','evict','unstable','utilc','lab','score']:
    v=te[c].fillna(te[c].median()); print(c, round(roc_auc_score(te[y],v),3))
print(te.groupby('r')[y].agg(['mean','size']).round(3))
print(te.groupby(pd.cut(te.nref,[0,1,2,4,8,200]))[y].agg(['mean','size']).round(3))
print(te.groupby('poverty')[y].mean())
print(te.groupby(te.date.dt.to_period('M'))[y].agg(['mean','size']).round(3).to_string())
print(te.groupby('n_housing')[y].agg(['mean','size']))
print(te.groupby(pd.cut(te.hh,[0,1,2,3,4,20]))[y].agg(['mean','size']))
