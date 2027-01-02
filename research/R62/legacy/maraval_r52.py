"""Maraval R52. Numerical experiment only. No measured flood stage or design clearance.
Run with Python 3.11 in a virtual environment. See README.txt for commands.
"""
from pathlib import Path
import argparse
import math
import hashlib
import json
import sys
import os
import platform
import importlib.metadata as md
os.environ.setdefault("MPLBACKEND", "Agg")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np
import pandas as pd
from sklearn.model_selection import LeaveOneGroupOut

HOME = Path(__file__).resolve().parent
G = 9.81
N = 0.035
S = 0.005
COLS = ['Q','B','b']
M = 'margin_m'
W = np.linspace(25,30,501)
SEED = 42
CHECKSUM='724b91e9a57ab8ef21fd056a88a404e0d5afa0acfa6503cf839c08b4892f0936'

def geometry(q,B):
    """Uniform rectangular approach. Invert Manning and solve the lossless energy equality."""
    if not (np.isfinite(q) and np.isfinite(B) and q>0 and B>0): raise ValueError('positive finite Q and B required')
    def flow(y):
        return B*y*(B*y/(B+2*y))**(2/3)*S**0.5/N
    lo,hi=0.,100.
    if flow(hi)<q: raise ValueError('No bracket for depth')
    for _ in range(80):
        y=(lo+hi)/2
        if flow(y)<q: lo=y
        else: hi=y
    assert abs(flow(y)-q)<1e-8
    E=y+(q/(B*y))**2/(2*G)
    limit=q/(G**.5*(2*E/3)**1.5)
    fr=q/(B*y)/(G*y)**.5
    assert abs(energy(q,E,limit))<1e-10
    assert abs(limit/B-fr*(3/(2+fr*fr))**1.5)<1e-10
    return y,fr,E,limit

def energy(q,E,b):
    if np.any(np.asarray(b)<=0):raise ValueError('Nonpositive width')
    return E-1.5*((q/b)**2/G)**(1/3)

def build():
    source=HOME/'flows.csv'
    if hashlib.sha256(source.read_bytes().replace(b'\r\n',b'\n')).hexdigest()!=CHECKSUM:
        raise ValueError('Use the unmodified flows.csv supplied with this research release.')
    flows=pd.read_csv(source)
    assert len(flows)==flows.Q_m3s.nunique()==36 and flows.storm.nunique()==12
    rows=[];sensitivity=[]
    for f in flows.itertuples(index=False):
        q=f.Q_m3s
        for B in (30,40,50):
            y,fr,E,L=geometry(q,B)
            state=dict(storm=f.storm,case=f.parameter_case,Q=q,B=B,y_m=y,Froude=fr,E_m=E,b_star_m=L)
            for b in (15,20,25,30):
                rows.append(dict(**state,b=b,margin_m=energy(q,E,b)))
            for angle in (0,15,30):
                for fraction in (0.,.2):
                    factor=math.cos(math.radians(angle))*(1-fraction)
                    nominal=L/factor
                    sensitivity.append(dict(**state,skew_deg=angle,blocked_fraction=fraction,
                        nominal_equality_m=nominal,exceeds_approach=nominal>B,
                        trial20_energy_margin_m=energy(q,E,20*factor)))
    return pd.DataFrame(rows),pd.DataFrame(sensitivity)

def estimate_width(widths,m):
    # Only accept a unique negative-to-nonnegative transition on the bracket.
    valid=(m>=0)
    flips=int(np.count_nonzero(valid[:-1]!=valid[1:]))
    if not valid[0] and valid[-1] and flips==1: return float(widths[np.argmax(valid)]),flips
    return np.nan,flips

def report(e):
    e=np.asarray(e)
    return dict(n=len(e),MAE=np.abs(e).mean(),RMSE=np.sqrt((e**2).mean()),
                bias=e.mean(),max_abs=np.abs(e).max())

def run(out,hydraulic_only=False):
    out.mkdir(parents=True,exist_ok=True)
    d,sens=build()
    assert len(d)==432 and len(sens)==648
    sens.to_csv(out/'opening_sensitivity.csv',index=False)
    d.to_csv(out/'hydraulic_reference.csv',index=False)
    if hydraulic_only: return
    from pycaret.regression import RegressionExperiment
    methods=['held','et','rf','line']
    records=[];detail=[];folds=[];seen=np.zeros(len(d),int)
    for fold,(it,iv) in enumerate(LeaveOneGroupOut().split(d,groups=d.storm),1):
        tr=d.iloc[it].copy();te=d.iloc[iv].copy()
        assert (len(tr),len(te))==(396,36) and set(tr.storm).isdisjoint(te.storm)
        seen[iv]+=1
        storm=te.storm.iloc[0]
        print(f'Fold {fold:02d}/12   {storm}',flush=True)
        te['flow_range']=np.select([te.Q<tr.Q.min(),te.Q>tr.Q.max()],['below','above'],default='within')
        for (B,b),grp in te.groupby(['B','b']):
            train=tr[(tr.B==B)&(tr.b==b)].sort_values('Q')
            x=train.Q.to_numpy(); y=train[M].to_numpy(); q=grp.Q.to_numpy()
            assert len(x)==33 and np.all(np.diff(x)>0)
            v=np.interp(q,x,y)
            j=np.clip(np.searchsorted(x,q)-1,0,len(x)-2)
            ext=y[j]+(q-x[j])*(y[j+1]-y[j])/(x[j+1]-x[j])
            te.loc[grp.index,'held']=v
            te.loc[grp.index,'line']=np.where((q>=x[0])&(q<=x[-1]),v,ext)
        exp=RegressionExperiment()
        exp.setup(data=tr[COLS+[M]].reset_index(drop=True),test_data=te[COLS+[M]].reset_index(drop=True),
                  target=M,preprocess=False,index=False,html=False,session_id=SEED,
                  n_jobs=1,verbose=False,system_log=False)
        # No automatic CV, model selection, refits on test data or geometry extrapolation.
        assert len(exp.get_config('X_train'))==396 and len(exp.get_config('X_test'))==36
        probes=te[(te.B==30)&(te.b==25)].copy()
        assert len(probes)==3 and probes.b_star_m.between(25.50,29.50).all()
        frames=[]
        for p in probes.itertuples():
            widths=np.r_[W,p.b_star_m+np.array([-.10,.10,-.50,.50,-.25,.25])]
            frames.append(pd.DataFrame({'Q':p.Q,'B':30.,'b':widths}))
        grid=pd.concat(frames,ignore_index=True)
        for model_id in ('et','rf'):
            fit=exp.create_model(model_id,n_estimators=100,cross_validation=False,verbose=False)
            # Use the fitted regressor directly to preserve full numerical precision.
            assert fit.random_state==SEED and fit.n_estimators==100
            te[model_id]=fit.predict(te[COLS])
            grid[model_id]=fit.predict(grid[COLS])
        for p in probes.itertuples():
            key=(te.Q==p.Q)&(te.B==30)
            u=te[key].sort_values('b')
            g=grid[grid.Q==p.Q].copy()
            w=g.b.to_numpy()
            g['held']=np.interp(w,u.b,u.held)
            g['line']=np.interp(w,u.b,u.line)
            # The response is affine in b^(-2/3) at fixed discharge and approach width.
            a,b=u.held.to_numpy()[-2:]
            z=(w**(-2/3)-25**(-2/3))/(30**(-2/3)-25**(-2/3))
            g['transformed']=a+z*(b-a)
            a2,b2=u.line.to_numpy()[-2:]
            g['combined']=a2+z*(b2-a2)
            for model_id in methods+['transformed','combined']:
                v=g[model_id].to_numpy()
                width,flips=estimate_width(W,v[:len(W)])
                records.append(dict(storm=storm,case=p.case,Q=p.Q,range=p.flow_range,method=model_id,
                    true_width_m=p.b_star_m,grid_width_m=width,error_m=width-p.b_star_m,flips=flips,
                    false_nonnegative_below=int(v[-2]>=0),false_negative_above=int(v[-1]<0),
                    minus_025_pred_m=v[-2],plus_025_pred_m=v[-1],
                    minus_010_pred_m=v[-6],plus_010_pred_m=v[-5],
                    minus_050_pred_m=v[-4],plus_050_pred_m=v[-3]))
        for model_id in methods:
            folds.append(dict(storm=storm,method=model_id,**report(te[model_id]-te[M])))
        detail.append(te)
    assert (seen==1).all()
    pred=pd.concat(detail).sort_index()
    limits=pd.DataFrame(records)
    assert len(limits)==216
    summary=[];threshold=[]
    for subset,z in [('all',pred),('outside',pred[pred.flow_range!='within']),*pred.groupby('flow_range')]:
        for method in methods:
            summary.append(dict(subset=subset,method=method,**report(z[method]-z[M])))
    for subset,x in [('all',limits),*limits.groupby('range')]:
        for method,g in x.groupby('method'):
            ok=g.dropna(subset=['error_m'])
            threshold.append(dict(subset=subset,method=method,attempts=len(g),unresolved=len(g)-len(ok),
                 false_nonnegative_below=g.false_nonnegative_below.sum(),false_negative_above=g.false_negative_above.sum(),
                 disagree_010=int((g.minus_010_pred_m>=0).sum()+(g.plus_010_pred_m<0).sum()),
                 disagree_025=int((g.minus_025_pred_m>=0).sum()+(g.plus_025_pred_m<0).sum()),
                 disagree_050=int((g.minus_050_pred_m>=0).sum()+(g.plus_050_pred_m<0).sum()),
                 **(report(ok.error_m) if len(ok) else {'n':0})))
    for filename,table in [('margins',pred),('by_storm',pd.DataFrame(folds)),('margin_scores',pd.DataFrame(summary)),
                           ('widths',limits),('width_scores',pd.DataFrame(threshold))]:
        table.to_csv(out/(filename+'.csv'),index=False)
    meta=dict(python=sys.version,platform=platform.platform(),seed=SEED,
        packages={p:md.version(p) for p in ['pycaret','numpy','pandas','scipy','scikit-learn','joblib']})
    (out/'environment.json').write_text(json.dumps(meta,indent=2))
    print('Margin errors, metres');print(pd.DataFrame(summary).query("subset=='all'").round(6).to_string(index=False))
    print('Width errors, metres. B = 30 m only');print(pd.DataFrame(threshold).query("subset=='all'").round(6).to_string(index=False))
    print('Saved:',out.resolve())

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,default=HOME/'results_r52')
    p.add_argument('--hydraulic-only',action='store_true')
    a=p.parse_args()
    run(a.out,a.hydraulic_only)
