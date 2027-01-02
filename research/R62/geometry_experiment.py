"""Synthetic lossless trapezoidal opening experiment. No surveyed geometry is used."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[k]='1'
os.environ['MPLBACKEND']='Agg'
from pathlib import Path
from functools import lru_cache
import sys, json, platform
import numpy as np
import pandas as pd
from scipy.optimize import brentq
from sklearn.ensemble import ExtraTreesRegressor, RandomForestRegressor
from sklearn.model_selection import LeaveOneGroupOut
from legacy import maraval_r52 as ref
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'results'; OUT.mkdir(exist_ok=True)
G=9.81
TRAIN_Z=(0.,.5,1.)
TEST_Z=(.75,2.,3.)
SEEDS=(42,43,44)
GRID=np.linspace(5,60,1101)
def area(y,b,z): return b*y+z*y*y
def top(y,b,z): return b+2*z*y
@lru_cache(maxsize=None)
def ecrit(q,b,z):
    if z==0:
        return 1.5*((q/b)**2/G)**(1/3)
    if b==0:
        y=(2*q*q/(G*z*z))**.2
    else:
        def f(y): return G*area(y,b,z)**3-q*q*top(y,b,z)
        y=brentq(f,1e-10,max(100.,(2*q*q/(G*z*z))**.2*2))
    return y+area(y,b,z)/(2*top(y,b,z))
def threshold(q,E,z):
    rect=q/(G**.5*(2*E/3)**1.5)
    if z==0: return rect
    if ecrit(q,0.,z)<=E: return 0.
    return brentq(lambda b:ecrit(q,b,z)-E,0.,max(100.,rect*2),xtol=1e-11)
def main():
    base,_=ref.build()
    base=base[base.b==25][['storm','case','Q','B','E_m']].copy()
    base=base.rename(columns={'E_m':'E'})
    rows=[]
    for p in base.itertuples(index=False):
        for z in TRAIN_Z:
            for b in (15.,20.,25.,30.):
                rows.append(dict(storm=p.storm,case=p.case,Q=p.Q,B=p.B,b=b,z=z,margin=p.E-ecrit(p.Q,b,z)))
    train=pd.DataFrame(rows)
    probes=[]
    for p in base[base.B==30].itertuples(index=False):
        for z in TEST_Z:
            truth=threshold(p.Q,p.E,z)
            assert 5<truth<60, (p.Q,z,truth)
            assert abs(p.E-ecrit(p.Q,truth,z))<1e-8
            rect=threshold(p.Q,p.E,0.)
            probes.append(dict(storm=p.storm,case=p.case,Q=p.Q,B=p.B,E=p.E,z=z,truth=truth,
              rect=rect,oracle=5+np.ceil((truth-5)/.05-1e-10)*.05))
    probes=pd.DataFrame(probes)
    # Check the general critical-energy implementation against the rectangular limit.
    for p in base.itertuples(index=False):
        for b in (15.,25.,30.):
            y=((p.Q/b)**2/G)**(1/3)
            assert abs(ecrit(p.Q,b,0.)-(y+(p.Q/(b*y))**2/(2*G)))<1e-10
    train.to_csv(OUT/'training_margins.csv',index=False)
    probes.to_csv(OUT/'threshold_reference.csv',index=False)
    result=[]
    for fold,(i,j) in enumerate(LeaveOneGroupOut().split(train,groups=train.storm),1):
        tr=train.iloc[i]; held=set(train.iloc[j].storm)
        assert not held.intersection(tr.storm)
        te=probes[probes.storm.isin(held)]
        for p in te.itertuples(index=False):
            common=dict(fold=fold,storm=p.storm,case=p.case,Q=p.Q,z=p.z,truth=p.truth)
            for name,estimate in [('rectangular_assumption',p.rect),('geometry_oracle_grid',p.oracle),('geometry_exact',p.truth)]:
                result.append(dict(**common,model=name,seed=0,estimate=estimate,error=estimate-p.truth,flips=1,
                     false_safe=np.nan,false_unsafe=np.nan))
        frames=[]
        for p in te.itertuples(index=False):
            widths=np.r_[GRID,p.truth-.1,p.truth+.1]
            frames.append(pd.DataFrame(dict(Q=p.Q,B=p.B,b=widths,z=p.z)))
        query=pd.concat(frames,ignore_index=True)
        for seed in SEEDS:
            for name,cls in [('rf',RandomForestRegressor),('et',ExtraTreesRegressor)]:
                for aware in (False,True):
                    cols=['Q','B','b']+(['z'] if aware else [])
                    model=cls(n_estimators=100,random_state=seed,n_jobs=1)
                    model.fit(tr[cols],tr.margin)
                    pred=model.predict(query[cols]).reshape(len(te),len(GRID)+2)
                    for p,v in zip(te.itertuples(index=False),pred):
                        width,flips=ref.estimate_width(GRID,v[:len(GRID)])
                        result.append(dict(fold=fold,storm=p.storm,case=p.case,Q=p.Q,z=p.z,truth=p.truth,
                          model=name+('_geometry' if aware else '_blind'),seed=seed,estimate=width,
                          error=width-p.truth,flips=flips,false_safe=int(v[-2]>=0),false_unsafe=int(v[-1]<0)))
        print('Fold',fold,'/ 12',flush=True)
    r=pd.DataFrame(result); r.to_csv(OUT/'threshold_predictions.csv',index=False)
    rows=[]
    for (z,model,seed),g in r.groupby(['z','model','seed']):
        e=g.error.dropna()
        rows.append(dict(z=z,model=model,seed=seed,attempted=len(g),resolved=len(e),
          mae=e.abs().mean(),rmse=np.sqrt((e**2).mean()),bias=e.mean(),
          false_safe=g.false_safe.sum(min_count=1),false_unsafe=g.false_unsafe.sum(min_count=1)))
    pd.DataFrame(rows).to_csv(OUT/'summary.csv',index=False)
    print(pd.DataFrame(rows).to_string(index=False))
if __name__=='__main__': main()
