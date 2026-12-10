import pandas as pd, numpy as np, json, warnings
warnings.filterwarnings('ignore')
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score, brier_score_loss, average_precision_score
a=pd.read_pickle('agg.pkl')
H=[30,60,90,180,365]
C=(pd.Timestamp('2025-01-01')-pd.Timestamp('2023-09-01')).days
# engineered, clipped intake features
a['hh_c']=a.hh.clip(1,10).fillna(2)
a['log_inc']=np.log1p(a.inc_hi.clip(0,20000).fillna(0))     # monthly income upper, capped 20k
a['log_incpov']=np.log1p(a.inc_pov.clip(0,10).fillna(1))
a['log_incalice']=np.log1p(a.inc_alice.clip(0,10).fillna(1))
a['pov']=(a.poverty=='Yes').astype(int)
a['log_k']=np.log1p(a.k.clip(0,50))
a['prior_any']=(a.prior_crisis>0).astype(int)
a['log_nref']=np.log1p(a.nref.clip(0,30))
regions=['Southwest','Southeast','East','South Central','Northeast','Chester','Northwest','Lehigh-Schuylkill','Central']
for r in regions: a['r_'+r]=(a.region.astype(str)==r).astype(int)
a['log_dsl']=np.log1p(a.days_since_last.clip(lower=0))
a['log_dsf']=np.log1p(a.days_since_first)
a['sin_m']=np.sin(2*np.pi*a.month/12); a['cos_m']=np.cos(2*np.pi*a.month/12)
a['county_c']=a.county.astype(str).astype('category').cat.codes
# 'intake' feature set = what a caller/form can supply
F_in=['hh_c','log_inc','log_incpov','log_incalice','pov','n_housing','n_util','n_food','n_other','homeless','evict','unstable','utilc','lab','log_k','prior_any']+['r_'+r for r in regions]
F_full=F_in+['log_nref','log_dsl','log_dsf','sin_m','cos_m','county_c']
rows=[];preds={}
for h in H:
    ok=a[f'ok{h}']==1
    tr=a[ok&((a.t+h)<=C)]
    te=a[ok&(a.t>=C)]
    y=f'y{h}'
    out={'h':h,'n_tr':len(tr),'n_te':len(te),'base_te':te[y].mean()}
    P={}
    P['persistence']=te.ever_crisis.values.astype(float)+1e-6*te.lab.values
    mu=tr[F_in].mean(); sd=tr[F_in].std().replace(0,1)
    lr=LogisticRegression(C=1.0,max_iter=300); lr.fit((tr[F_in]-mu)/sd,tr[y])
    P['LR']=lr.predict_proba((te[F_in]-mu)/sd)[:,1]
    gb=HistGradientBoostingClassifier(max_iter=150,learning_rate=0.08,max_depth=5,min_samples_leaf=100,categorical_features=[F_full.index('county_c')],random_state=0)
    gb.fit(tr[F_full],tr[y]); P['GB']=gb.predict_proba(te[F_full])[:,1]
    # intake-only GB, to compare to LR
    gb2=HistGradientBoostingClassifier(max_iter=150,learning_rate=0.08,max_depth=4,min_samples_leaf=100,random_state=0).fit(tr[F_in],tr[y]); P['GB_intake']=gb2.predict_proba(te[F_in])[:,1]
    for k,v in P.items():
        out['auc_'+k]=roc_auc_score(te[y],v)
        out['ap_'+k]=average_precision_score(te[y],v)
        if k!='persistence': out['brier_'+k]=brier_score_loss(te[y],v); out['meanp_'+k]=v.mean()
    rows.append(out); preds[h]=(te[['interaction_id','client_id','k','lab','gender','veteran','age','region',y]].assign(**{('p_'+k):v for k,v in P.items()}))
    # final LR on all resolved data (train+test) for the tool
    full=a[ok]; mu2=full[F_in].mean(); sd2=full[F_in].std().replace(0,1)
    lr2=LogisticRegression(C=1.0,max_iter=300).fit((full[F_in]-mu2)/sd2,full[y])
    json.dump({'h':h,'features':F_in,'mu':mu2.tolist(),'sd':sd2.tolist(),'coef':lr2.coef_[0].tolist(),'b':float(lr2.intercept_[0]),'n':int(len(full)),'base':float(full[y].mean())},open(f'lr_{h}.json','w'))
    print(h,{k:(round(v,4) if isinstance(v,float) else v) for k,v in out.items()},flush=True)
pd.DataFrame(rows).to_csv('results_ind.csv',index=False)
pd.to_pickle(preds,'preds.pkl')
