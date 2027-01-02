"""Audit grid resolution and compare methods on common resolved cases."""
import os
os.environ['MPLBACKEND']='Agg'
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parent
O=R/'results'; F=R/'figures'
O.mkdir(exist_ok=True); F.mkdir(exist_ok=True)
def main():
 t=pd.read_csv(R/'input/r61_transfer_thresholds.csv')
 t=t[t.model=='adaptive_combined'].copy()
 t['oracle']=5+np.ceil((t.truth_m-5)/.05-1e-10)*.05
 t['oracle_error']=t.oracle-t.truth_m
 t['same']=np.isclose(t.estimate_m,t.oracle,atol=1e-8,rtol=0)
 t.to_csv(O/'r61_grid_audit.csv',index=False)
 a=t.groupby('domain').agg(trials=('same','size'),matches=('same','sum'),
   adaptive_mae=('error_m',lambda x:x.abs().mean()),oracle_mae=('oracle_error',lambda x:x.abs().mean()))
 a.to_csv(O/'r61_grid_summary.csv')
 r=pd.read_csv(O/'threshold_predictions.csv')
 common=[]
 for (z,seed),g in r[r.seed!=0].groupby(['z','seed']):
  p=g.pivot(index=['storm','case'],columns='model',values='error')
  c=p.dropna()
  for m in p:
   common.append(dict(z=z,seed=seed,model=m,attempted=len(p),resolved=int(p[m].notna().sum()),
      all_model_common=len(c),common_mae=c[m].abs().mean(),resolved_mae=p[m].abs().mean()))
 pd.DataFrame(common).to_csv(O/'common_support.csv',index=False)
 print(a.to_string())
if __name__=='__main__': main()
