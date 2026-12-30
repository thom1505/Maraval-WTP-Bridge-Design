"""Maraval R53: controlled opening-spacing study. All inputs are hypothetical.
Run from this directory under the R52 Python 3.11 environment. See README.md.
"""
import os
for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']:
    os.environ[key]='1'
os.environ['MPLBACKEND']='Agg'
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from sklearn.model_selection import LeaveOneGroupOut
from sklearn.ensemble import RandomForestRegressor, ExtraTreesRegressor
import maraval_r52 as ref

HOME=Path(__file__).resolve().parent
GRIDS={'U5':np.arange(15,31,5.),'U2p5':np.arange(15,31,2.5),
       'U1':np.arange(15,31,1.),'F7':np.array([15.,20.,25.,26.25,27.5,28.75,30.])}
SEEDS=[42,7,19,73,101]
OFFSETS=np.array([-.10,.10,-.25,.25,-.50,.50])
COLS=ref.COLS
Y=ref.M
def training(widths):
    old,_=ref.build()
    base=old[old.b==25].drop(columns=['b',Y]).copy()
    d=base.merge(pd.DataFrame(dict(b=widths)),how='cross')
    # Same order and equations as R52, including scalar floating-point operations.
    d[Y]=[ref.energy(r.Q,r.E_m,r.b) for r in d.itertuples()]
    return d
def evaluate(name,seed,model,fold,probes,pred,stats):
    n=len(ref.W)
    out=[]
    for row,v in zip(probes.itertuples(),pred.reshape((len(probes),-1))):
        w,k=ref.estimate_width(ref.W,v[:n])
        a=dict(grid=name,seed=seed,model=model,fold=fold,storm=row.storm,case=row.case,Q=row.Q,
            domain=row.domain,truth=row.b_star_m,estimate=w,error=w-row.b_star_m,changes=k,
            m2750=v[250],m2751=v[251],**stats)
        for j,offset in enumerate(['010','025','050']):
            a['below_'+offset]=v[n+2*j]
            a['above_'+offset]=v[n+2*j+1]
        out.append(a)
    return out
def run(name,dest,mode):
    widths=GRIDS[name]
    d=training(widths)
    rec=[]; splits=[]; original=[]
    for fold,(i,j) in enumerate(LeaveOneGroupOut().split(d,groups=d.storm),1):
        tr=d.iloc[i].copy(); te=d.iloc[j].copy()
        assert len(tr)==99*len(widths) and len(te)==9*len(widths)
        assert set(tr.storm).isdisjoint(te.storm) and set(tr.Q).isdisjoint(te.Q)
        probes=te[(te.B==30)&(te.b==25)].copy()
        probes['domain']=np.where(probes.Q.between(tr.Q.min(),tr.Q.max()),'in','out')
        assert len(probes)==3 and probes.b_star_m.between(25.5,29.5).all()
        grid=pd.concat([pd.DataFrame(dict(Q=r.Q,B=30.,b=np.r_[ref.W,r.b_star_m+OFFSETS]))
                        for r in probes.itertuples()],ignore_index=True)
        if mode=='primary':
            from pycaret.regression import RegressionExperiment
            exp=RegressionExperiment()
            exp.setup(data=tr[COLS+[Y]].reset_index(drop=True),test_data=te[COLS+[Y]].reset_index(drop=True),
                      target=Y,preprocess=False,index=False,html=False,session_id=42,n_jobs=1,
                      verbose=False,system_log=False)
            assert len(exp.get_config('X_train'))==len(tr) and len(exp.get_config('X_test'))==len(te)
            seeds=[42]
        else:
            seeds=SEEDS
        for seed in seeds:
            for method,cls in [('rf',RandomForestRegressor),('et',ExtraTreesRegressor)]:
                if mode=='primary':
                    fit=exp.create_model(method,n_estimators=100,cross_validation=False,verbose=False)
                else:
                    fit=cls(n_estimators=100,random_state=seed,n_jobs=1)
                    fit.fit(tr[COLS].astype('float32'),tr[Y].astype('float32'))
                assert fit.random_state==seed and len(fit.estimators_)==100
                preds=fit.predict(grid[COLS])
                cuts=[t.tree_.threshold[t.tree_.feature==2] for t in fit.estimators_]
                nmid=sum(np.any(c==27.5) for c in cuts)
                splits.append(dict(grid=name,model=method,seed=seed,fold=fold,
                   trees=len(cuts),trees_with_27p5=nmid,width_nodes=sum(map(len,cuts)),
                   distinct_width_splits=len(np.unique(np.concatenate(cuts)))))
                if mode=='primary' and name=='U5' and method=='rf':
                    assert set(np.concatenate(cuts))=={17.5,22.5,27.5}
                    assert nmid==100
                rec+=evaluate(name,seed,method,fold,probes,preds,{})
                if mode=='primary':
                    common=te[te.b.isin(GRIDS['U5'])].copy()
                    original.append(common.assign(model=method,pred=fit.predict(common[COLS]))[['storm','case','Q','B','b','model',Y,'pred']])
        if mode=='primary':
            # Flow end-slope extension for each opening. Use the training grid only.
            z=tr[tr.B==30].pivot(index='Q',columns='b',values=Y).sort_index()
            Q=z.index.to_numpy()
            part={'linear':[],'combined':[]}
            for p in probes.itertuples():
                r=np.clip(np.searchsorted(Q,p.Q)-1,0,len(Q)-2)
                a=z.iloc[r].values+(z.iloc[r+1].values-z.iloc[r].values)*((p.Q-Q[r])/(Q[r+1]-Q[r]))
                w=np.r_[ref.W,p.b_star_m+OFFSETS]
                part['linear'].extend(np.interp(w,widths,a))
                part['combined'].extend(np.interp(-w**(-2/3),-widths**(-2/3),a))
            for method,values in part.items():
                rec+=evaluate(name,0,method,fold,probes,np.array(values),{})
        print(name,mode,'fold',fold,'of 12',flush=True)
    dest.mkdir(parents=True,exist_ok=True)
    pd.DataFrame(rec).to_csv(dest/f'{name}_{mode}.csv',index=False)
    pd.DataFrame(splits).to_csv(dest/f'{name}_{mode}_splits.csv',index=False)
    if original:
        pd.concat(original).to_csv(dest/f'{name}_common.csv',index=False)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--grid',choices=[*GRIDS,'all'],default='all')
    parser.add_argument('--mode',choices=['primary','repeat','both'],default='both')
    parser.add_argument('--out',type=Path,default=HOME/'results')
    a=parser.parse_args()
    for name in (GRIDS if a.grid=='all' else [a.grid]):
        for mode in (['primary','repeat'] if a.mode=='both' else [a.mode]):
            run(name,a.out,mode)
