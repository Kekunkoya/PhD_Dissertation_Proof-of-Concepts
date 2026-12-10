import pandas as pd, numpy as np, json
a=pd.read_pickle('agg.pkl')
a['hhc']=a.hh.clip(1,10).fillna(2).round().astype(int)
pl=a.groupby('hhc').pov_lvl.median().round(1)
al=a.groupby(['region','hhc']).alice.median()
allhh=a.groupby('hhc').alice.median()
regs=sorted(a.region.dropna().unique())
tab={}
for r in regs:
    tab[r]=[]
    for h in range(1,11):
        v=al.get((r,h),np.nan)
        if not np.isfinite(v): v=allhh.get(h,np.nan)
        tab[r].append(None if not np.isfinite(v) else round(float(v)))
tab['_all']=[round(float(allhh.get(h))) for h in range(1,11)]
models={}
for h in [30,60,90,180,365]:
    m=json.load(open(f'lr_{h}.json')); models[h]={k:m[k] for k in ['features','mu','sd','coef','b','n','base']}
ci=pd.read_csv('results_ind_ci.csv').round(4).to_dict('records')
fa=pd.read_csv('fairness_ind.csv').round(4).to_dict('records')
res=pd.read_csv('results_ind.csv'); print(res.to_string())
out=dict(pov=[float(pl.get(h)) for h in range(1,11)],alice=tab,models=models,ci=ci,fair=fa)
open('/home/sandbox/hsan-poc-v10/ind-horizon-data.js','w').write('window.HSAN_IND='+json.dumps(out,separators=(',',':'))+';\n')
print(regs, tab['Out of State/Other'] if 'Out of State/Other' in tab else None, len(json.dumps(out)))
print([ (r,tab[r][:3]) for r in tab])
