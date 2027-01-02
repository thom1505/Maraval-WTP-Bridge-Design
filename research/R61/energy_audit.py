"""Reconstruct energy balances from the numeric native-output snapshot.
Alternative friction averages are diagnostics and do not identify HEC internals.
"""
from pathlib import Path
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'results';OUT.mkdir(exist_ok=True)
G=9.81
native=pd.read_csv(ROOT/'input/native_snapshot.csv')
rows=[]
for case,d in native.groupby('case_id'):
 d=d.sort_values('river_station',ascending=False).reset_index(drop=True)
 rs=d.river_station.to_numpy();ws=d.hec_ws_m.to_numpy()
 eg=d.energy_m.to_numpy();vel=d.velocity_ms.to_numpy()
 alpha=d.alpha.to_numpy();sf=d.sf.to_numpy()
 flow=d.flow_m3s.to_numpy();k=d.conveyance.to_numpy()
 vh=alpha*vel**2/(2*G)
 for i in range(len(rs)-1):
  L=rs[i]-rs[i+1];dv=vh[i+1]-vh[i]
  c=.3 if dv>0 else .5;loss=c*abs(dv)
  for method,sbar in [('arithmetic',(sf[i]+sf[i+1])/2),
       ('geometric',np.sqrt(max(sf[i]*sf[i+1],0))),
       ('average_conveyance',((flow[i]+flow[i+1])/(k[i]+k[i+1]))**2),
       ('harmonic',2*sf[i]*sf[i+1]/(sf[i]+sf[i+1]))]:
   rows.append(dict(case_id=case,upstream_rs=rs[i],downstream_rs=rs[i+1],
       method=method,energy_drop_m=eg[i]-eg[i+1],velocity_head_change_m=dv,
       transition_loss_m=loss,friction_loss_m=L*sbar,residual_m=eg[i]-eg[i+1]-L*sbar-loss))
py=pd.read_csv(ROOT/'input/R58C_python_profiles.csv')
for case,g in py[py.case_id.isin(['B01','B02'])].groupby('case_id'):
 g=g.sort_values('river_station',ascending=False).reset_index(drop=True)
 q=108.694;n=.035
 y=g.depth_m.to_numpy();b=g.width_m.to_numpy();rs=g.river_station.to_numpy()
 vel=g.velocity_ms.to_numpy();eg=g.energy_grade_relative_m.to_numpy()
 sf=(q*n/((b*y)*(b*y/(b+2*y))**(2/3)))**2;vh=vel**2/(2*G)
 for i in range(len(g)-1):
  dv=vh[i+1]-vh[i];c=.3 if b[i+1]<b[i] else .5 if b[i+1]>b[i] else 0.
  loss=c*abs(dv);fr=(rs[i]-rs[i+1])*(sf[i]+sf[i+1])/2
  rows.append(dict(case_id=case,upstream_rs=rs[i],downstream_rs=rs[i+1],
   method='python_arithmetic_width_rule',energy_drop_m=eg[i]-eg[i+1],
   velocity_head_change_m=dv,transition_loss_m=loss,friction_loss_m=fr,
   residual_m=eg[i]-eg[i+1]-fr-loss))
d=pd.DataFrame(rows);d.to_csv(OUT/'energy_pairs.csv',index=False)
s=d.groupby(['case_id','method']).residual_m.agg(
    pairs='size',mae=lambda x:x.abs().mean(),max_abs=lambda x:x.abs().max()).reset_index()
s.to_csv(OUT/'energy_summary.csv',index=False);print(s.to_string(index=False))
