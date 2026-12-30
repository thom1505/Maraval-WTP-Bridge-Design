"""Check reference identities, row counts, score arithmetic and reproducibility."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd

def check(p):
    r=Path(__file__).parent/'reference_r52'
    data=pd.read_csv(p/'margins.csv')
    w=pd.read_csv(p/'widths.csv')
    a=pd.read_csv(p/'opening_sensitivity.csv')
    assert len(data)==432 and len(w)==216 and len(a)==648
    assert data.groupby('storm').size().eq(36).all() and data.storm.nunique()==12
    assert data.groupby(['storm','case']).size().eq(12).all()
    assert data.groupby(['B','b','Q']).size().eq(1).all()
    assert (data.flow_range!='within').sum()==72
    assert set(data.loc[data.flow_range!='within','storm'])=={'250mm_60min','100mm_360min'}
    assert data.groupby(['B','b']).margin_m.apply(lambda v:np.sign(v).nunique()).eq(1).all()
    assert w.groupby('method').size().eq(36).all()
    assert ((a.nominal_equality_m*(1-a.blocked_fraction)*np.cos(np.deg2rad(a.skew_deg))-a.b_star_m).abs()<1e-9).all()
    np.testing.assert_allclose(data.margin_m, data.E_m*(1-(data.b_star_m/data.b)**(2/3)),atol=1e-11,rtol=0)
    scores=pd.read_csv(p/'margin_scores.csv').query("subset=='all'")
    for row in scores.itertuples():
        e=(data[row.method]-data.margin_m)
        np.testing.assert_allclose([e.abs().mean(),np.sqrt((e*e).mean()),e.mean(),e.abs().max()],[row.MAE,row.RMSE,row.bias,row.max_abs],atol=1e-10)
    for v in pd.read_csv(p/'width_scores.csv').query("subset=='all'").itertuples():
        z=w[w.method==v.method]
        e=z.grid_width_m-z.true_width_m
        np.testing.assert_allclose(e.abs().mean(),v.MAE,atol=1e-10)
        assert int(e.isna().sum())==v.unresolved
        for s in ['010','025','050']:
            count=(z['minus_'+s+'_pred_m']>=0).sum()+(z['plus_'+s+'_pred_m']<0).sum()
            assert count==getattr(v,'disagree_'+s)
    print('Passed checks for cases, analytical identities, score arithmetic and probe counts.')
    for name in ['margin_scores.csv','width_scores.csv']:
        ref=pd.read_csv(r/name); new=pd.read_csv(p/name)
        pd.testing.assert_frame_equal(new[['subset','method']],ref[['subset','method']])
        try:
            np.testing.assert_allclose(new.select_dtypes('number'),ref.select_dtypes('number'),atol=1e-6,rtol=1e-5)
            print(name, 'agrees with the bundled run within tolerance.')
        except AssertionError:
            print('WARNING:',name,'differs from the bundled scores. Review versions and results before citation.')
if __name__=='__main__':
    check(Path(sys.argv[1]) if len(sys.argv)>1 else Path('results_r52'))
