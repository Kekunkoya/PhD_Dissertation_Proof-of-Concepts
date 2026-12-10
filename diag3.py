import pandas as pd, numpy as np, warnings
warnings.filterwarnings('ignore')
from sklearn.metrics import roc_auc_score
P=pd.read_pickle('preds.pkl')
for h in [30,90,365]:
    te=P[h]; y=f'y{h}'; rows=[]
    for r,s in te.groupby(te.region.astype(str)):
        if s[y].sum()>=30 and s[y].nunique()>1:
            rows.append((r,len(s),round(s[y].mean(),4),*[round(roc_auc_score(s[y],s[c]),3) for c in ['p_persistence','p_LR','p_GB']]))
    print(h); [print(' ',x) for x in rows]
    w=np.array([x[1] for x in rows]); 
    print('  weighted within-region AUC LR', round(np.average([x[4] for x in rows],weights=w),3),'GB',round(np.average([x[5] for x in rows],weights=w),3),'pers',round(np.average([x[3] for x in rows],weights=w),3))
