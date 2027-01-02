# R62 hydraulic threshold research supplement

This is an exploratory synthetic experiment. It does not validate bridge dimensions or flood levels at Maraval.

## Contents

- geometry_experiment.py generates grouped, held-out trapezoidal-opening predictions and summaries.
- validate.py checks the critical-energy calculation against independent numerical minimisation and tests threshold roots.
- analyze.py audits R61 grid resolution and calculates common-support comparisons.
- plot_geometry.py produces the geometry figure as PDF, SVG and 400 dpi PNG.
- build_paper.py creates the editable IEEE-style draft from the supplied template.
- legacy/ contains the original synthetic flow input and reference implementation.
- input/ contains the original manuscript template and R61 transfer predictions used for the grid audit.
- results/ contains per-trial predictions, training margins, threshold references and summaries.

## Reproduce

Use Python 3.11 in a virtual environment. On Windows PowerShell, from this folder:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe validate.py
.\.venv\Scripts\python.exe geometry_experiment.py
.\.venv\Scripts\python.exe analyze.py
.\.venv\Scripts\python.exe plot_geometry.py
.\.venv\Scripts\python.exe build_paper.py
```

The geometry experiment trains 100-tree scikit-learn regressors for three seeds. The nominal approach uses n = 0.035 and S = 0.005. The opening and approach have equal invert elevations, unit energy coefficient and no losses. Test flow groups are excluded from training. Thresholds are found on a 0.05 m grid. The reference is the exact solution of the same idealised model. The continuous rectangular assumption deliberately ignores trapezoidal geometry. The exact geometry grid comparator rounds the continuous reference upward.

Threshold MAE is calculated on resolved cases. common_support.csv reports errors on cases resolved by all four tree methods for each seed and slope. The range across three seeds measures algorithm variation only. It does not represent uncertainty in site conditions.

The original R61 input and template retain their original source attribution. The schematic HEC-RAS and satellite material in the template has not been independently revalidated in R62.
