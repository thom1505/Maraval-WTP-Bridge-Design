"""Supplemental deterministic interpolation diagnostic, no new storm observations."""
from study import *
def dense():
    states,_=ref.build()
    q=states.Q.unique()
    Q=q.min()+(q.max()-q.min())*(np.arange(200)+0.5)/200
    assert np.min(abs(Q[:,None]-q))>1.e-7
    limits=np.array([ref.geometry(x,30)[3] for x in Q])
    assert np.all((limits>25.5)&(limits<29.5))
    probes=pd.DataFrame(dict(Q=Q,B=30.,b_star_m=limits,domain='in',storm='supplement',case=np.arange(200)))
    grid=pd.concat([pd.DataFrame(dict(Q=r.Q,B=30.,b=np.r_[ref.W,r.b_star_m+OFFSETS])) for r in probes.itertuples()],ignore_index=True)
    items=[]
    for name,widths in GRIDS.items():
        d=training(widths)
        for seed in SEEDS:
            for label,cls in [('et',ExtraTreesRegressor),('rf',RandomForestRegressor)]:
                fit=cls(n_estimators=100,random_state=seed,n_jobs=1)
                fit.fit(d[COLS].astype('float32'),d[Y].astype('float32'))
                pred=fit.predict(grid[COLS])
                items.extend(evaluate(name,seed,label,0,probes,pred,{}))
        z=d[d.B==30].pivot(index='Q',columns='b',values=Y).sort_index()
        vals=np.array([np.interp(Q,z.index,z[b]) for b in widths]).T
        for tag in ['linear','combined']:
            y=[]
            for row,L in zip(vals,limits):
                w=np.r_[ref.W,L+OFFSETS]
                y.extend(np.interp(w,widths,row) if tag=='linear' else np.interp(-w**(-2/3),-widths**(-2/3),row))
            items.extend(evaluate(name,0,tag,0,probes,np.array(y),{}))
        print(name,'complete',flush=True)
    df=pd.DataFrame(items)
    assert len(df)==4*12*200 and df['changes'].eq(1).all() and df.estimate.notna().all()
    df.to_csv(HOME/'results'/'supplement.csv',index=False)
    x=df.assign(ae=df.error.abs()).groupby(['grid','model','seed']).ae.mean()
    print(x.groupby(level=[0,1]).agg(['min','median','max']))
    x.rename('mae').reset_index().to_csv(HOME/'results'/'supplement_scores.csv',index=False)
if __name__=='__main__':dense()
