"""Sensitivity of the Python standard-step profile to loss formulations.
No HEC-RAS runs are performed. Variants are diagnostic and are not calibrated.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import brentq
ROOT=Path(__file__).resolve().parent
P=pd.read_csv(ROOT/'input/R58C_python_profiles.csv')
N=pd.read_csv(ROOT/'input/native_snapshot.csv')
G=9.81;Q=108.694;n=.035
def quantities(y,b,z):
    A=b*y; R=A/(b+2*y); K=A*R**(2/3)/n
    v=Q/A; vh=v*v/(2*G)
    return z+y+vh,vh,(Q/K)**2,K
def solve(b,z,y0,friction,transition):
    ys=[y0]
    for i in range(1,len(b)):
        yd=ys[-1];bd=b[i-1];bu=b[i]
        ed,vd,sfd,kd=quantities(yd,bd,z[i-1])
        def residual(y):
            eu,vu,sfu,ku=quantities(y,bu,z[i])
            sf=(sfu+sfd)/2 if friction=='arithmetic' else (2*Q/(ku+kd))**2
            dv=vd-vu
            if transition=='width':
                c=.3 if bd<bu else .5 if bd>bu else 0.
            else:
                c=.3 if dv>0 else .5
            return eu-ed-5*sf-c*abs(dv)
        yc=(Q**2/(G*bu**2))**(1/3)
        grid=np.geomspace(yc*(1+1e-7),max(30,yd*5,yc*5),140)
        vals=[residual(y) for y in grid]
        roots=[brentq(residual,a,c,xtol=1e-12) for a,c,fa,fc in
               zip(grid[:-1],grid[1:],vals[:-1],vals[1:]) if fa*fc<0]
        if not roots: raise ValueError(f'No subcritical root at {i}')
        ys.append(max(roots))
    return np.asarray(ys)
def main():
    rows=[]
    for case,p in P[P.case_id.isin(['B01','B02'])].groupby('case_id'):
        p=p.sort_values('river_station').reset_index(drop=True)
        native=N[N.case_id==case].sort_values('river_station')
        assert np.array_equal(p.river_station,native.river_station)
        b=p.width_m.to_numpy();z=p.bed_relative_m.to_numpy()
        for bc,y0 in [('specified',p.depth_m.iloc[0]),('native_observed',native.hec_ws_m.iloc[0]-z[0])]:
            for fr in ['arithmetic','average_conveyance']:
                for tr in ['width','velocity_sign']:
                    y=solve(b,z,y0,fr,tr)
                    e=z+y-native.hec_ws_m.to_numpy()
                    delta=z+y-p.water_surface_relative_m.to_numpy()
                    for j in range(len(y)):
                        rows.append(dict(case_id=case,boundary=bc,friction=fr,transition=tr,
                          river_station=p.river_station.iloc[j],wse_m=z[j]+y[j],
                          error_native_m=e[j],difference_original_m=delta[j]))
    d=pd.DataFrame(rows)
    d.to_csv(ROOT/'results/reconciled_profiles.csv',index=False)
    s=d.groupby(['case_id','boundary','friction','transition']).error_native_m.agg(
      sections='size',mae_m=lambda v:v.abs().mean(),max_abs_m=lambda v:v.abs().max()).reset_index()
    s.to_csv(ROOT/'results/reconciliation_summary.csv',index=False)
    print(s.to_string(index=False))
if __name__=='__main__':main()
