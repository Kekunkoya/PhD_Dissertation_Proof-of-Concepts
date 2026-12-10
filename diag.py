import pandas as pd, numpy as np, warnings
warnings.filterwarnings('ignore')
from sklearn.metrics import roc_auc_score
from sklearn.linear_model import LogisticRegression
P=pd.read_pickle('preds.pkl'); a=pd.read_pickle('agg.pkl')
for h in [30,90,365]:
    te=P[h]; y=f'y{h}'
    print('h',h,'rate all',te[y].mean().round(4))
    for name,m in [('new k=0',te.k==0),('k>=1',te.k>=1),('k>=1 &no prior crisis',(te.k>=1)&(te.lab==0))]:
        s=te[m]; print(' ',name,len(s),'rate',s[y].mean().round(4),{c:round(roc_auc_score(s[y],s[c]),3) for c in ['p_persistence','p_LR','p_GB']} if s[y].nunique()>1 else '')
    print('  k only AUC', round(roc_auc_score(te[y],te.k),3))
    print('  by k bucket rate:', te.groupby(pd.cut(te.k,[-1,0,1,3,9,1000]))[y].agg(['mean','size']).round(3).to_dict('index'))
