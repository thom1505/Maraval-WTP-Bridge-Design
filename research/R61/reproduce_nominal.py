"""Regenerate the R60 nominal threshold predictions used by nominal.py."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
os.environ['MPLBACKEND']='Agg'
from pathlib import Path
import numpy as np,pandas as pd
from sklearn.model_selection import LeaveOneGroupOut
from pycaret.regression import RegressionExperiment
from legacy import maraval_r52 as ref
root=Path(__file__).resolve().parent
d,_=ref.build();rows=[]
for i,j in LeaveOneGroupOut().split(d,groups=d.storm):
 tr=d.iloc[i];te=d.iloc[j]
 exp=RegressionExperiment()
 exp.setup(data=tr[ref.COLS+[ref.M]].reset_index(drop=True),test_data=te[ref.COLS+[ref.M]].reset_index(drop=True),
  target=ref.M,preprocess=False,index=False,html=False,session_id=42,n_jobs=1,verbose=False,system_log=False)
 probes=te[(te.B==30)&(te.b==25)]
 group=tr[(tr.B==30)&(tr.b==25)].sort_values('Q')
 x=group.Q.to_numpy();y=group[ref.M].to_numpy()+1.5*((x/25)**2/ref.G)**(1/3)
 fits={m:exp.create_model(m,n_estimators=100,cross_validation=False,verbose=False) for m in ('et','rf')}
 for p in probes.itertuples():
  k=int(np.clip(np.searchsorted(x,p.Q)-1,0,len(x)-2))
  E=y[k]+(p.Q-x[k])*(y[k+1]-y[k])/(x[k+1]-x[k])
  grid=pd.DataFrame(dict(Q=p.Q,B=30.,b=ref.W))
  values={m:f.predict(grid) for m,f in fits.items()}
  values['physics_interp']=ref.energy(p.Q,E,ref.W)
  for m,v in values.items():
   w,c=ref.estimate_width(ref.W,v)
   rows.append(dict(storm=p.storm,case=p.case,Q=p.Q,model=m,reference_m=p.b_star_m,
                    estimate_m=w,changes=c,error_m=w-p.b_star_m))
pd.DataFrame(rows).to_csv(root/'input/R60_threshold_predictions.csv',index=False)
