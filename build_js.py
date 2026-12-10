import json,pandas as pd,numpy as np
H=[30,60,90,180,365]
res=pd.concat([pd.read_csv(f'res_{h}.csv').assign(h=h) if 'h' not in pd.read_csv(f'res_{h}.csv').columns else pd.read_csv(f'res_{h}.csv') for h in H])
ci=pd.read_csv('ci2.csv');sub=pd.read_csv('sub2.csv');cal=pd.read_csv('cal2.csv');fair=pd.read_csv('fair2.csv')
ex=json.load(open('xgb_export.json'));pa=json.load(open('pov_alice.json'))
def r(x,n=6):
    return None if pd.isna(x) else round(float(x),n)
rows=[]
for _,a in res.iterrows():
    m=a['model'];h=int(a['h'])
    c=ci[(ci.h==h)&(ci.model==m)]
    row={'h':h,'model':m,'val':r(a['val_auc']),'auc':r(a['test_auc']),'ap':r(a['test_ap']),'brier':r(a['brier']),'meanp':r(a['mean_p']),'n_tr':int(a['n_tr']),'n_te':int(a['n_te']),'base_te':r(a['base_te'],4)}
    if len(c): row.update({'lo':r(c.lo.iloc[0]),'hi':r(c.hi.iloc[0]),'d':r(c.d.iloc[0]),'dlo':r(c.dlo.iloc[0]),'dhi':r(c.dhi.iloc[0]),'dLR':r(c.dLR.iloc[0]),'dLRlo':r(c.dLRlo.iloc[0]),'dLRhi':r(c.dLRhi.iloc[0])})
    rows.append(row)
print(sorted(set(x['model'] for x in rows)))
S=[{k:(None if (isinstance(v,float) and np.isnan(v)) else v) for k,v in d.items()} for d in sub.to_dict('records')]
for d in S:
    for k in ('rate','auc'):
        if d[k] is not None: d[k]=round(d[k],4)
C=[{'h':int(d['h']),'decile':int(d['decile']),'n':int(d['n']),'pred':round(d['pred'],4),'obs':round(d['obs'],4)} for d in cal.to_dict('records')]
F=[{'h':int(d['h']),'attr':d['attr'],'group':d['group'],'n':int(d['n']),'obs':round(d['obs'],4),'pred':round(d['pred'],4),'auc':round(d['auc'],3),'flag_top10':round(d['flag_top10'],4)} for d in fair.to_dict('records')]
X={'features':ex['features'],'models':{h:{'n':m['n'],'base':round(m['base'],5),'bs':m['bs'],'regshare':{k:round(v,4) for k,v in m['regshare'].items()},'trees':m['trees']} for h,m in ex['models'].items()}}
out={'pov':pa['pov'],'alice':pa['alice'],'xgb':X,'res':rows,'sub':S,'cal':C,'fair':F}
js='/* HSAN PoC v12: individual 211 prediction data. XGBoost trees (intake features), model comparison, calibration, subgroup and audit tables. No client rows. */\nwindow.HSAN_IND='+json.dumps(out,separators=(',',':'))+';\n'
open('/home/sandbox/hsan-poc-v12/ind-horizon-data.js','w').write(js);print(len(js))
