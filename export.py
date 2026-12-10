import json, numpy as np, pandas as pd, xgboost as xgb, warnings
warnings.filterwarnings('ignore')
from feats import *
a,F_in,F_full,regions=load()
H=[30,60,90,180,365]; out={}
C=(pd.Timestamp('2025-01-01')-pd.Timestamp('2023-09-01')).days
assert not a[F_in].isna().any().any()
def dump(bst):
    cfg=json.loads(bst.save_config()); base=float(str(cfg['learner']['learner_model_param']['base_score']).strip('[]'))
    T=[]
    for tj in bst.get_dump(dump_format='json'):
        t=json.loads(tj); f=[];th=[];l=[];r=[]
        def walk(n):
            i=len(f); f.append(-1);th.append(0);l.append(-1);r.append(-1)
            if 'leaf' in n: th[i]=round(n['leaf'],5)
            else:
                f[i]=F_in.index(n['split']); th[i]=float(str(np.float32(n['split_condition'])))
                ch={c['nodeid']:c for c in n['children']}
                l[i]=walk(ch[n['yes']]); r[i]=walk(ch[n['no']])
            return i
        walk(t); T.append([f,th,l,r])
    return base,T
def js_pred(base,T,x):
    z=np.log(base/(1-base))
    for f,th,l,r in T:
        i=0
        while f[i]>=0: i=l[i] if np.float32(x[f[i]])<np.float32(th[i]) else r[i]
        z+=th[i]
    return 1/(1+np.exp(-z))
for h in H:
    y=f'y{h}'; full=a[a[f'ok{h}']==1]
    m=xgb.XGBClassifier(n_estimators=200,max_depth=4,learning_rate=0.05,subsample=0.8,colsample_bytree=0.8,min_child_weight=20,tree_method='hist',n_jobs=16,random_state=0,eval_metric='logloss').fit(full[F_in],full[y])
    base,T=dump(m.get_booster())
    s=full[F_in].sample(300,random_state=1); pj=np.array([js_pred(base,T,r) for r in s.values]); pp=m.predict_proba(s)[:,1]
    print(h,len(full),round(full[y].mean(),4),'max diff',np.abs(pj-pp).max(),flush=True)
    rs=full.region.astype(str).value_counts(normalize=True)
    out[h]={'n':int(len(full)),'base':float(full[y].mean()),'bs':base,'trees':T,'regshare':{r:float(rs.get(r,0)) for r in regions}}
    # median reference values
    out[h]['mean_p']=float(m.predict_proba(full[F_in])[:,1].mean())
json.dump({'features':F_in,'regions':regions,'models':out},open('xgb_export.json','w'),separators=(',',':'))
import os; print(os.path.getsize('xgb_export.json'))
