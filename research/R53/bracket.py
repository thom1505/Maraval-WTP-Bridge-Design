"""Separate design experiment. Seven direct margin calls at most, for a known Q, B, n and S.
Only clear, perpendicular openings from 15 through 30 m are searched. No tree fitting here.
"""
from study import HOME, GRIDS, ref, pd, np
def locate(q,e,method):
    def margin(b):
        return ref.energy(q,e,b)
    lo,hi=15.,30.
    left,right=margin(lo),margin(hi)
    if left>0 or right<0:
        return ('below' if left>0 else 'above'),2,np.nan,np.nan
    assert left<0 and right>0, 'Handle exact endpoint roots before using a new case set'
    if method=='bisect':
        for _ in range(5):
            mid=(lo+hi)/2
            if margin(mid)<0:lo=mid
            else:hi=mid
    else:
        g=GRIDS[method]
        signs=[False]+[margin(b)>=0 for b in g[1:-1]]+[True]
        j=signs.index(True)
        lo,hi=g[j-1],g[j]
    return 'inside',7,lo,hi
def main():
    dst=HOME/'results'
    data=pd.read_csv(dst/'hydraulic_states.csv')
    records=[]
    for x in data.itertuples():
        for method in ('U2p5','F7','bisect'):
            status,calls,lo,hi=locate(x.Q,x.E,method)
            if status=='inside':
                assert lo<=x.b_star<=hi
            else:
                assert x.b_star<15 if status=='below' else x.b_star>30
            records.append(dict(storm=x.storm,case=x.case,Q=x.Q,B=x.B,n=x.n,S=x.S,truth=x.b_star,
              family='reference' if x.n==.035 else 'alternative',method=method,status=status,
              calls=calls,lo=lo,hi=hi,midpoint=(hi+lo)/2,abs_error=abs((hi+lo)/2-x.b_star)))
    t=pd.DataFrame(records)
    assert len(t)==3240
    t.to_csv(dst/'brackets.csv',index=False)
    lines=[]
    for (family,method),g in t.groupby(['family','method']):
        u=g[g.status=='inside']
        lines.append(dict(family=family,method=method,n_states=len(g),inside=len(u),below=(g.status=='below').sum(),
                    above=(g.status=='above').sum(),calls=g.calls.sum(),mae=u.abs_error.mean(),
                    max_abs=u.abs_error.max(),over_025=(u.abs_error>.25).sum(),max_interval=(u.hi-u.lo).max()))
    z=pd.DataFrame(lines)
    assert z.query("method=='bisect'").max_abs.max()<=15/64+1e-10
    z.to_csv(dst/'bracket_scores.csv',index=False)
    print(z.round(5).to_string(index=False))
    print('Alternative inputs, uniform grid counts by B:')
    print(pd.crosstab(t.query("method=='U2p5' and family=='alternative'").B,t.query("method=='U2p5' and family=='alternative'").status))
if __name__=='__main__':main()
