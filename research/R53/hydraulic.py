"""Conditional opening checks. No survey elevations, design flood or performance criteria."""
import itertools
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import brentq
import maraval_r52 as ref
HOME=Path(__file__).resolve().parent
def compute():
    d,_=ref.build()
    pairs=[(.035,.005)]+list(itertools.product([.030,.045,.060],[.001,.003,.006]))
    states=[]
    for n,s in pairs:
        for p in d.query('b==20').itertuples():
            B=p.B; q=p.Q
            def residual(h):
                a=h*B
                return a*(a/(B+2*h))**(2/3)*np.sqrt(s)/n-q
            y=brentq(residual,1.e-9,100,xtol=1.e-12)
            u=q/(B*y)
            Fr=u/(ref.G*y)**.5
            E=y+u*u/(2*ref.G)
            threshold=B*Fr*(3/(2+Fr**2))**1.5
            assert abs(ref.energy(q,E,threshold))<1e-9 and abs(residual(y))<1e-7
            if n==.035 and s==.005:
                np.testing.assert_allclose([threshold,y,E],[p.b_star_m,p.y_m,p.E_m],atol=1e-9,rtol=0)
            entry=dict(storm=p.storm,case=p.case,Q=q,B=B,n=n,S=s,y=y,Fr=Fr,E=E,b_star=threshold,
                       bracket_25_30=(25<threshold<=30))
            for opening in [20,25,30]:
                for tag,fac in [('clear',1.),('blocked20',.80),('skew30_blocked20',.80*np.cos(np.radians(30.)))]:
                    margin=ref.energy(q,E,opening*fac)
                    assert (margin>=0)==(opening*fac>=threshold)
                    entry[f'm{opening}_{tag}']=margin
            states.append(entry)
    df=pd.DataFrame(states)
    assert len(df)==1080 and not df.duplicated(['n','S','Q','B']).any()
    out=HOME/'results';out.mkdir(exist_ok=True)
    df.to_csv(out/'hydraulic_states.csv',index=False)
    rows=[]
    for (n,s),x in df.groupby(['n','S']):
        v=x[x.B==30]
        item=dict(n=n,S=s,N=len(x),min_Fr=x.Fr.min(),max_Fr=x.Fr.max(),min_threshold_B30=v.b_star.min(),
                  max_threshold_B30=v.b_star.max(),bracket_B30_count=int(v.bracket_25_30.sum()))
        for key in [k for k in x if k.startswith('m')]:
            item['neg_'+key]=int((x[key]<0).sum())
        rows.append(item)
    table=pd.DataFrame(rows)
    table.to_csv(out/'hydraulic_counts.csv',index=False)
    print(table.round(4).to_string(index=False))
    print('Across alternative inputs only:')
    print((df[df.n!=.035].filter(regex='^m')<0).sum())
    print('approach widths and bracket counts:')
    print(df.groupby(['n','S','B']).bracket_25_30.sum().unstack())
    return table
if __name__=='__main__':compute()
