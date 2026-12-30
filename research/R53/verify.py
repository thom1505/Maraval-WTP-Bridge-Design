"""Check full precision R52 parity, PyCaret parity and counts. Build published tables."""
from study import *
def summarise(x):
    assert len(x)==36 and x.storm.nunique()==12 and x.Q.nunique()==36
    assert x.groupby('storm').size().eq(3).all() and (x.domain=='out').sum()==6
    assert x.changes.eq(1).all() and x.estimate.notna().all()
    np.testing.assert_allclose(x.estimate-x.truth,x.error,rtol=0,atol=1e-11)
    d=dict(N=len(x),unique=x.estimate.nunique(),mae=x.error.abs().mean(),max_abs=x.error.abs().max(),
           bias=x.error.mean(),in_mae=x[x.domain=='in'].error.abs().mean(),out_mae=x[x.domain=='out'].error.abs().mean())
    for s in ['010','025','050']:
        d['below_'+s]=int((x['below_'+s]>=0).sum())
        d['above_'+s]=int((x['above_'+s]<0).sum())
        d['disagree_'+s]=d['below_'+s]+d['above_'+s]
    return d
def check():
    dst=HOME/'results'
    old=pd.read_csv(HOME/'reference_r52'/'widths.csv')
    co=pd.read_csv(HOME/'reference_r52'/'margins.csv')
    summary=[];folds=[];common=[];diag=[]
    for name,widths in GRIDS.items():
        a=pd.read_csv(dst/f'{name}_primary.csv')
        b=pd.read_csv(dst/f'{name}_repeat.csv')
        s=pd.read_csv(dst/f'{name}_primary_splits.csv')
        c=pd.read_csv(dst/f'{name}_common.csv')
        assert len(a)==144 and len(b)==360 and len(s)==24 and s.trees.eq(100).all()
        assert set(b.seed)==set(SEEDS)
        key=['model','storm','case']
        lhs=a[a.seed==42].sort_values(key).reset_index(drop=True)
        rhs=b[b.seed==42].sort_values(key).reset_index(drop=True)
        pd.testing.assert_frame_equal(lhs,rhs,atol=1e-10,rtol=0)
        if name=='U5':
            assert s[s.model=='rf'].trees_with_27p5.sum()==1200
            rf=a[a.model=='rf']
            assert (rf.m2750<0).all() and (rf.m2751>=0).all()
            assert np.allclose(rf.estimate,27.51)
            for m,o in [('et','et'),('rf','rf'),('linear','line'),('combined','combined')]:
                v=old[old.method==o].sort_values('Q')
                u=a[a.model==m].sort_values('Q')
                np.testing.assert_allclose(u[['truth','estimate','Q']],v[['true_width_m','grid_width_m','Q']],atol=1e-10,rtol=0)
                for f in ['010','025','050']:
                    np.testing.assert_allclose(u[['below_'+f,'above_'+f]],v[['minus_'+f+'_pred_m','plus_'+f+'_pred_m']],atol=1e-10,rtol=0)
        for m,x in c.groupby('model'):
            assert len(x)==432
            if name=='U5':
                np.testing.assert_allclose(x.sort_values(['Q','B','b']).pred,co.sort_values(['Q','B','b'])[m],atol=1e-10,rtol=0)
            e=x.pred-x[Y]
            common.append(dict(grid=name,model=m,MAE=e.abs().mean(),sign_errors=int(((x.pred>=0)!=(x[Y]>=0)).sum())))
        data=pd.concat([b,a[a.seed==0]])
        for (model,seed),x in data.groupby(['model','seed']):
            summary.append(dict(grid=name,n_widths=len(widths),training_rows=99*len(widths),model=model,seed=seed,**summarise(x)))
            for storm,h in x.groupby('storm'):
                folds.append(dict(grid=name,model=model,seed=seed,storm=storm,mae=h.error.abs().mean()))
            if model=='rf':
                idx=np.searchsorted(widths,x.truth)
                mid=(widths[idx-1]+widths[idx])/2
                oracle=ref.W[np.searchsorted(ref.W,mid,side='right')]
                diag.append(dict(grid=name,seed=seed,midpoint_matches=np.isclose(oracle,x.estimate).sum(),midpoint_mae=abs(oracle-x.truth).mean()))
    z=pd.DataFrame(summary)
    z.to_csv(dst/'scores.csv',index=False)
    f=pd.DataFrame(folds);f.to_csv(dst/'by_storm.csv',index=False)
    pd.DataFrame(common).to_csv(dst/'common_scores.csv',index=False)
    pd.DataFrame(diag).to_csv(dst/'midpoint_diagnostic.csv',index=False)
    print(z[z.seed.isin([0,42])][['grid','model','mae','in_mae','out_mae','disagree_025','below_025','above_025']].round(6).to_string(index=False))
    print(z.groupby(['grid','model']).mae.agg(['min','median','max']).round(6))
    x=f[f.model.isin(['rf','et'])].pivot(index=['model','seed','storm'],columns='grid',values='mae')
    print('Storm group MAE lower on F7 than U2p5', (x.F7<x.U2p5).groupby(level=[0,1]).sum())
    print('COMMON',common)
    assert len(pd.read_csv(dst/'hydraulic_states.csv'))==1080
    print('PASS. Original scores and probes matched. PyCaret and scikit-learn matched at seed 42.')
if __name__=='__main__':check()
