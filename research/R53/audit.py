"""Additional checks advertised in the paper using saved predictions."""
from pathlib import Path
import numpy as np, pandas as pd
home=Path(__file__).resolve().parent/'results'
d=pd.read_csv(home/'R52'/'margins.csv')
w=pd.read_csv(home/'R52'/'widths.csv')
assert d.margin_m.ge(0).sum()==36 and (d.query('b==20').margin_m<0).all()
assert (d.query('B==30 and b==30').margin_m>=0).all()
q=d.query('B==30 and b>=25')
t=q.pivot(index='Q',columns='b',values='line')
h=-t[25]/(t[30]-t[25])
u=((1-h)*25**(-2/3)+h*30**(-2/3))**(-3/2)
v=w[w.method=='combined'].set_index('Q').sort_index()
np.testing.assert_allclose(np.ceil(u*100)/100,v.grid_width_m,atol=1.e-10)
e=u-v.true_width_m
print('Unrounded combined MAE and bias',abs(e).mean(),e.mean())
print('Midpoint 27.5 MAE',abs(27.5-v.true_width_m).mean())
r=pd.read_csv(home/'scores.csv')
assert len(r)==48 and r.N.eq(36).all()
assert pd.read_csv(home/'common_scores.csv').sign_errors.eq(0).all()
x=pd.read_csv(home/'supplement.csv')
assert len(x)==9600 and x.changes.eq(1).all() and x.estimate.notna().all()
b=pd.read_csv(home/'brackets.csv')
assert len(b)==3240 and b.groupby(['storm','case','B','n','S']).status.nunique().eq(1).all()
y=b[(b.status=='inside')&(b.method=='bisect')]
np.testing.assert_allclose(y.hi-y.lo,15/32)
assert y.abs_error.max()<=15/64+1e-10
print('PASS. Sensitivity and supplemental checks completed.')
