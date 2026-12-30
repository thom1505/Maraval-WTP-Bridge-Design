"""Reproduce the R07 simulation benchmark, optionally adding a PyCaret run."""
from pathlib import Path
import argparse
import hashlib
import sys

import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.model_selection import LeaveOneGroupOut

HERE = Path(__file__).resolve().parent
Q = 'peak_m3_s'
WIDTHS = ['assumed_approach_width_m', 'assumed_opening_width_m']
FEATURES = [Q] + WIDTHS
TARGET = 'energy_margin_m'
SEED = 42


def read_csv(filename, expected):
    path = HERE / filename
    blob = path.read_bytes()
    digest = hashlib.sha1(b'blob %d\0' % len(blob) + blob).hexdigest()
    if digest != expected:
        raise ValueError(f'Input differs from the archived GitHub data: {filename}')
    return pd.read_csv(path)


def load():
    energy = read_csv('energy_screen.csv', 'baec80ed6f0318f2b038af4c49ec3b62819f62e8')
    storms = read_csv('r05_summary.csv', 'c9edcebb81f198e7c23d0b4c18f49a366e4a66af')
    d = energy.merge(storms[['scenario', 'rain_mm', 'duration_min', Q]],
                     on='scenario', how='left', validate='many_to_one', suffixes=('', '_r05'))
    np.testing.assert_allclose(d[Q], d[Q + '_r05'], rtol=1e-10)
    np.testing.assert_allclose(d[TARGET], d.approach_energy_m - d.throat_min_energy_m, atol=1e-12)
    assert len(d) == 432 and d.scenario.nunique() == 36
    assert not d.duplicated(['scenario'] + WIDTHS).any()
    assert d.groupby(WIDTHS).size().eq(36).all()
    d['family'] = d.rain_mm.astype(str) + 'mm_' + d.duration_min.astype(str) + 'min'
    assert d.family.nunique() == 12 and d.groupby('family').size().eq(36).all()
    return d[['scenario', 'rain_mm', 'duration_min', 'family'] + FEATURES + [TARGET]].copy()


def pycaret_prediction(train, test):
    # Explicit outer folds. The holdout is never used for tuning or refitting.
    from pycaret.regression import RegressionExperiment
    columns = FEATURES + [TARGET]
    exp = RegressionExperiment()
    exp.setup(data=train[columns].reset_index(drop=True),
              test_data=test[columns].reset_index(drop=True),
              index=False, target=TARGET, session_id=SEED, preprocess=False,
              n_jobs=1, html=False, verbose=False)
    model = exp.create_model('et', n_estimators=100, cross_validation=False, verbose=False)
    pred = exp.predict_model(model, data=test[FEATURES].reset_index(drop=True), verbose=False)
    return pred['prediction_label'].to_numpy()


def benchmark(d, add_pycaret):
    methods = ['interpolation', 'extra_trees']
    if add_pycaret:
        import pycaret
        print('PyCaret', pycaret.__version__)
        methods.append('pycaret_et')
    seen = np.zeros(len(d), dtype=int)
    for train_ids, test_ids in LeaveOneGroupOut().split(d, groups=d.family):
        train, test = d.iloc[train_ids], d.iloc[test_ids]
        assert not set(train.family).intersection(test.family)
        assert not set(train.scenario).intersection(test.scenario)
        assert len(train) == 396 and len(test) == 36
        seen[test_ids] += 1
        for (a, b), rows in test.groupby(WIDTHS):
            ref = train[(train[WIDTHS[0]] == a) & (train[WIDTHS[1]] == b)].sort_values(Q)
            assert len(ref) == 33 and ref[Q].is_unique
            # Linear between neighbours and constant at either end beyond the training range.
            d.loc[rows.index, 'interpolation'] = np.interp(rows[Q], ref[Q], ref[TARGET])
            d.loc[rows.index, 'flow_range'] = np.select(
                [rows[Q] < ref[Q].min(), rows[Q] > ref[Q].max()], ['below', 'above'], default='within')
        et = ExtraTreesRegressor(n_estimators=100, random_state=SEED, n_jobs=1)
        et.fit(train[FEATURES], train[TARGET])
        d.loc[test_ids, 'extra_trees'] = et.predict(test[FEATURES])
        if add_pycaret:
            d.loc[test_ids, 'pycaret_et'] = pycaret_prediction(train, test)
    assert (seen == 1).all() and np.isfinite(d[methods].to_numpy()).all()
    assert d.flow_range.notna().all()
    summaries = []
    for subset, rows in [('all', d), *list(d.groupby('flow_range')), *list(d.groupby('family'))]:
        for method in methods:
            err = (rows[method] - rows[TARGET]).to_numpy()
            summaries.append(dict(subset=subset, method=method, rows=len(rows),
                                  mae_m=np.abs(err).mean(), rmse_m=np.sqrt(np.mean(err**2)),
                                  max_abs_error_m=np.abs(err).max(), mean_error_m=err.mean()))
    return pd.DataFrame(summaries)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pycaret', action='store_true', help='Add the optional PyCaret Extra Trees model')
    parser.add_argument('--out', type=Path, default=HERE / 'rerun', help='Folder for new CSVs')
    args = parser.parse_args()
    print('Python', sys.version.split()[0], 'numpy', np.__version__, 'pandas', pd.__version__, 'sklearn', sklearn.__version__)
    data = load()
    scores = benchmark(data, args.pycaret)
    args.out.mkdir(parents=True, exist_ok=True)
    data.to_csv(args.out / 'predictions.csv', index=False)
    scores.to_csv(args.out / 'scores.csv', index=False)
    print(scores[scores.subset.isin(['all', 'above', 'below', 'within'])].to_string(index=False))
    print(data.groupby(WIDTHS)[TARGET].agg(['size', 'min', 'max']).to_string())
    print('Output folder', args.out)
