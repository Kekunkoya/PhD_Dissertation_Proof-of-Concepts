import pandas as pd, numpy as np, json
a=pd.read_pickle('agg.pkl')
a['hhc']=a.hh.clip(1,10).fillna(2).round().astype(int)
print(pd.crosstab(pd.cut(a.inc_pov,[-1,0.5,1,1.25,1.5,2,5,1e9]),a.poverty,normalize='index').round(3))
pl=a.groupby('hhc').pov_lvl.median().round(1).to_dict(); print(pl)
al=a.groupby(['region','hhc']).alice.median().round(0)
print(al.unstack().head(10))
print(a.groupby('hhc').size().to_dict())
# income typical
print(a.inc_hi.clip(0,20000).quantile([.1,.25,.5,.75,.9]).to_dict())
