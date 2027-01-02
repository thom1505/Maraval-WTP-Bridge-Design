"""Reproduce the R53 combined interpolation baseline on the R60 held-out groups."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'): os.environ[k]='1'
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.model_selection import LeaveOneGroupOut
from legacy import maraval_r52 as ref
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'results';OUT.mkdir(exist_ok=True)
d,_=ref.build()
widths=ref.W
offsets=np.array([-.5,.5,-.25,.25,-.1,.1])
rows=[]
for fold,(i,j) in enumerate(LeaveOneGroupOut().split(d,groups=d.storm),1):
    tr,te=d.iloc[i],d.iloc[j]
    assert set(tr.storm).isdisjoint(te.storm)
    z=tr[tr.B==30].pivot(index='Q',columns='b',values=ref.M).sort_index()
    x=z.index.to_numpy(); b=z.columns.to_numpy(dtype=float)
    for p in te[(te.B==30)&(te.b==25)].itertuples():
        j=int(np.clip(np.searchsorted(x,p.Q)-1,0,len(x)-2))
        v=z.iloc[j].to_numpy()+(p.Q-x[j])*(z.iloc[j+1].to_numpy()-z.iloc[j].to_numpy())/(x[j+1]-x[j])
        w=np.r_[widths,p.b_star_m+offsets]
        pred=np.interp(-w**(-2/3),-b**(-2/3),v)
        est,changes=ref.estimate_width(widths,pred[:len(widths)])
        rows.append(dict(storm=p.storm,case=p.case,Q=p.Q,model='combined_R53_style',
            reference_m=p.b_star_m,estimate_m=est,changes=changes,error_m=est-p.b_star_m,
            false_safe_010=int(pred[-2]>=0),false_unsafe_010=int(pred[-1]<0),
            false_safe_025=int(pred[-4]>=0),false_unsafe_025=int(pred[-3]<0),
            false_safe_050=int(pred[-6]>=0),false_unsafe_050=int(pred[-5]<0)))
t=pd.DataFrame(rows);t.to_csv(OUT/'nominal_combined.csv',index=False)
old=pd.read_csv(ROOT/'input/R60_threshold_predictions.csv')
a=pd.concat([old.rename(columns={'error_m':'error_m'}),t],ignore_index=True)
pivot=a.pivot(index=['storm','case'],columns='model',values='error_m')
common=pivot.dropna()
out=[]
for name in pivot:
    e=common[name]
    out.append(dict(model=name,attempts=len(pivot),resolved=int(pivot[name].notna().sum()),
      common=len(common),mae_m=e.abs().mean(),rmse_m=np.sqrt((e*e).mean()),
      bias_m=e.mean(),max_abs_m=e.abs().max()))
pd.DataFrame(out).to_csv(OUT/'nominal_common_summary.csv',index=False)
print(pd.DataFrame(out).to_string(index=False))
