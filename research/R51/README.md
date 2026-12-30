# Maraval WTP bridge | PyCaret research pilot

## What to try next

Can a regression model reproduce simulated peak discharge (m³/s) for Maraval storms it has never seen, especially the largest ones? The hydrology checkpoint lists 28,224 scenarios including 12,096 exact replays. The individual records for that ensemble were unavailable for this pilot. Recover or regenerate one record per run before attempting that study.

1. Record the source storm, rainfall depth and duration, rainfall timing pattern, curve number, lag or concentration time where it varies, and simulated peak discharge. Use consistent units and the same definition of peak across the runs. Store the replay identity and storm family for splitting only.
2. Deduplicate exact replays. Keep every variant of a source storm together. Hold out a separate set of extreme storms before comparing models. Fit preprocessing and tune models within grouped training folds. Exclude runoff volume, calculated hydrograph values, and any output-derived inputs.
3. Compare PyCaret regression models against a simple baseline using the same splits. Report mean absolute error (MAE), root mean squared error, peak underprediction in the largest cases, and runtime relative to the original simulation. Avoid claims about observed flooding until independent local observations are available.

## Pilot using the available R07 table

The narrower question here is whether machine learning improves on interpolation for reproducing a known calculation. The measured quantity for scoring is the difference between a prediction and R07's calculated specific-energy margin in metres. The margin equals approach specific energy minus the minimum specific energy required at the assumed opening. A negative value indicates an energy shortfall under those assumptions. This simplified calculation cannot establish flood level, freeboard, bridge capacity or safety.

The two archived CSV files contain 36 hypothetical hydrographs, each evaluated for 12 combinations of approach width and opening width. The code groups them by rainfall depth and duration. Each of 12 rounds holds out three hydrographs and all 36 associated geometry rows. Each of the 432 rows is predicted once. The same widths appear in training and testing. This evaluates new rainfall combinations at familiar geometries.

Only simulated peak discharge and the two assumed widths enter the model. The benchmark compares 100 extremely randomized trees (Extra Trees, seed 42) with linear interpolation over discharge for each width pair. Interpolation uses the nearest endpoint outside the training range. No hyperparameters were selected using these results.

### Results from scikit-learn and NumPy

| Test cases | Rows | Interpolation MAE (m) | Extra Trees MAE (m) |
|---|---:|---:|---:|
| All held-out rows | 432 | 0.0378 | 0.0424 |
| Within training flow range | 360 | 0.0026 | 0.0081 |
| Below training minimum | 36 | 0.1322 | 0.1322 |
| Above training maximum | 36 | 0.2958 | 0.2958 |

For the largest simulated flow, with an assumed 50 m approach and 15 m opening, both methods predicted about −4.25 m against the computed −5.07 m. The absolute error was 0.82 m of specific energy. The high-flow subset represents one hypothetical storm family (250 mm over 60 minutes). It provides no estimate of actual flood frequency.

Keep the R07 equation for this calculation. The sign of the margin is constant within each width pair across this grid, so a classifier could recover every sign from the widths alone. That would tell us little about flooding.

## Running the code on Windows

Extract the entire ZIP and open PowerShell in the folder containing maraval_pilot.py. The input files must stay next to the script. The archived results are in results/scores.csv and results/predictions.csv. New runs use separate folders.

### Reproduce the completed benchmark

The original run used Python 3.12.16 with these packages.

    py -3.12 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install numpy==2.3.5 pandas==2.2.3 scikit-learn==1.8.0
    .\.venv\Scripts\python.exe maraval_pilot.py

### Optional PyCaret run

Use Python 3.11 in a separate environment. PyCaret was unavailable in the original runtime, so this additional path and its installation have not been tested. The code adds PyCaret's Extra Trees estimator to the same external splits. It does not tune the estimator or use the held-out rows for refitting. Versions can affect results.

    py -3.11 -m venv .pycaret
    .\.pycaret\Scripts\python.exe -m pip install pycaret==3.3.2 scikit-learn==1.4.2 joblib==1.3.2
    .\.pycaret\Scripts\python.exe maraval_pilot.py --pycaret --out pycaret_results

## Sources

- [Maraval R07 method and assumptions](https://github.com/thom1505/Maraval-WTP-Bridge-Design/blob/main/revisions/R07/README.md)
- [Energy screen](https://github.com/thom1505/Maraval-WTP-Bridge-Design/blob/main/revisions/R07/energy_screen.csv) and [R05 summary](https://github.com/thom1505/Maraval-WTP-Bridge-Design/blob/main/revisions/R07/r05_summary.csv). The script checks both Git blob hashes.
- [Integrated preliminary hydrology checkpoint](https://github.com/thom1505/Maraval-WTP-Bridge-Design/blob/main/04_Hydrological_Analysis/Integrated_Preliminary_Hydrology_Checkpoint_2026-12-15.md)
- [PyCaret regression documentation](https://pycaret.readthedocs.io/en/latest/api/regression.html?highlight=regression+compare_models) and [PyCaret 3.3.2](https://pypi.org/project/pycaret/3.3.2/)
