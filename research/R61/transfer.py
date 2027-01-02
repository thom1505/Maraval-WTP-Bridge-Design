"""Exploratory grouped transfer test on synthetic rectangular Manning channels."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[k]='1'
os.environ['MPLBACKEND']='Agg'
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import brentq
from sklearn.model_selection import LeaveOneGroupOut
from pycaret.regression import RegressionExperiment
from legacy import maraval_r52 as ref
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'results'; OUT.mkdir(exist_ok=True)
G=9.81
TRAIN=[(n,s) for n in (.03,.06) for s in (.001,.006)]
TEST=[(n,s) for n in (.03,.045,.06) for s in (.001,.003,.006) if (n,s) not in TRAIN]
TEST += [(.075,.003),(.045,.009),(.075,.009),(.025,.0008)]
def state(q,B,n,s):
    def discharge(y):
        a=B*y
        return a*(a/(B+2*y))**(2/3)*s**.5/n
    y=brentq(lambda y:discharge(y)-q,1e-9,200)
    E=y+(q/(B*y))**2/(2*G)
    return E,q/(G**.5*(2*E/3)**1.5)
def margin(q,E,b):
    return E-1.5*((q/np.asarray(b))**2/G)**(1/3)
def make_data():
    original,_=ref.build()
    base=original[original.b==25][['storm','case','Q','B']].copy()
    records=[]
    for n,s in TRAIN+TEST+[(.035,.005)]:
        for r in base.itertuples(index=False):
            E,star=state(r.Q,r.B,n,s)
            for b in (15.,20.,25.,30.):
                records.append((r.storm,r.case,r.Q,r.B,b,n,s,E,star,float(margin(r.Q,E,b))))
    return pd.DataFrame(records,columns=['storm','case','Q','B','b','n','S','E','star','margin'])
def interp_extrap(x,y,v):
    j=int(np.clip(np.searchsorted(x,v)-1,0,len(x)-2))
    return y[j]+(v-x[j])*(y[j+1]-y[j])/(x[j+1]-x[j])
def main():
    d=make_data()
    widths=np.linspace(5,60,1101)
    rows=[]; margins=[]; nominal=[]
    base=d[(d.n==.035)&(d.S==.005)]
    for fold,(i,j) in enumerate(LeaveOneGroupOut().split(base,groups=base.storm),1):
        tr=base.iloc[i]; te=base.iloc[j]
        held=set(te.storm)
        assert not held.intersection(tr.storm)
        aug=d[~d.storm.isin(held)].merge(pd.DataFrame(TRAIN,columns=['n','S']),on=['n','S'])
        test=d[d.storm.isin(held)].merge(pd.DataFrame(TEST,columns=['n','S']),on=['n','S'])
        probes=test[(test.B==30)&(test.b==25)].copy()
        fits={}
        for label,train,cols in [('fixed',tr,['Q','B','b']),('augmented',aug,['Q','B','b','n','S'])]:
            exp=RegressionExperiment()
            exp.setup(data=train[cols+['margin']].reset_index(drop=True),target='margin',
                test_data=te[cols+['margin']].reset_index(drop=True),preprocess=False,
                index=False,html=False,session_id=42,n_jobs=1,verbose=False,system_log=False)
            for method in ('rf','et'):
                fits[label+'_'+method]=(exp.create_model(method,n_estimators=100,cross_validation=False,verbose=False),cols)
        for name,(fit,cols) in fits.items():
            pr=fit.predict(test[cols])
            e=test[['storm','case','Q','B','b','n','S','margin']].copy()
            e['model']=name;e['error']=pr-e.margin
            margins.append(e)
        for p in probes.itertuples(index=False):
            q=p.Q
            offsets=np.array([-.5,.5,-.25,.25,-.1,.1])
            w=np.r_[widths,p.star+offsets]
            grid=pd.DataFrame(dict(Q=q,B=30.,b=w,n=p.n,S=p.S))
            values={name:fit.predict(grid[cols]) for name,(fit,cols) in fits.items()}
            # Interpolate margins across training Q and transformed width. Fixed baseline
            # uses reference margins; adaptive baseline recalculates training margins
            # from the governing equation for the requested n and S.
            train_q=sorted(tr.Q.unique())
            for label in ('fixed_combined','adaptive_combined'):
                if label=='fixed_combined':
                    tab=tr[tr.B==30].pivot(index='Q',columns='b',values='margin').sort_index()
                else:
                    tab=pd.DataFrame([[float(margin(x,state(x,30,p.n,p.S)[0],b)) for b in (15,20,25,30)]
                                      for x in train_q],index=train_q,columns=[15,20,25,30])
                atq=np.array([interp_extrap(tab.index.to_numpy(),tab[b].to_numpy(),q) for b in tab.columns])
                z=-tab.columns.to_numpy(dtype=float)**(-2/3)
                values[label]=np.array([interp_extrap(z,atq,-v**(-2/3)) for v in w])
            for name,v in values.items():
                width,changes=ref.estimate_width(widths,v[:len(widths)])
                rows.append(dict(fold=fold,storm=p.storm,case=p.case,Q=q,n=p.n,S=p.S,
                    domain='interior' if (p.n,p.S) in TEST[:5] else 'exterior',
                    model=name,truth_m=p.star,estimate_m=width,error_m=width-p.star,changes=changes,
                    false_safe_010=int(v[-2]>=0),false_unsafe_010=int(v[-1]<0),
                    false_safe_025=int(v[-4]>=0),false_unsafe_025=int(v[-3]<0),
                    false_safe_050=int(v[-6]>=0),false_unsafe_050=int(v[-5]<0)))
        print('fold',fold,'/12',flush=True)
    t=pd.DataFrame(rows); m=pd.concat(margins,ignore_index=True)
    t.to_csv(OUT/'transfer_thresholds.csv',index=False)
    m.to_csv(OUT/'transfer_margin_errors.csv',index=False)
    summaries=[]
    for (domain,model),g in t.groupby(['domain','model']):
        e=g.error_m.dropna()
        summaries.append(dict(domain=domain,model=model,trials=len(g),resolved=len(e),
          mae_m=e.abs().mean(),rmse_m=np.sqrt((e**2).mean()),max_abs_m=e.abs().max(),
          **{k:int(g[k].sum()) for k in g.columns if k.startswith('false_')}))
    s=pd.DataFrame(summaries)
    s.to_csv(OUT/'transfer_summary.csv',index=False)
    print(s.to_string(index=False))
if __name__=='__main__': main()
