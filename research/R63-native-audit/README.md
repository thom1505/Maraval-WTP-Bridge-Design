# R63 native profile graph audit

Uses the public numeric snapshot in research/R61/input/native_snapshot.csv.
Adjacent sections form directed edges. River-station differences are used as
length proxies. Residual = upstream energy minus downstream energy minus
friction and transition losses. Transition coefficients 0.3 and 0.5 are
assumed for increasing and decreasing velocity head respectively.

Four friction averages are compared. Results include edge residuals, signed
cumulative closure and absolute residuals. This extends the R61 audit with
cumulative and location diagnostics. It does not establish HEC-RAS internals,
field validation or bridge safety. Actual reach lengths and section conventions
need verification.

Source inspiration: Bentivoglio et al. (2023), https://doi.org/10.5194/hess-27-4227-2023
This is a steady graph diagnostic, not an implementation of the SWE-GNN.
## Figures and manuscript

The [R63 research page](index.html) presents local and cumulative B02 residuals.
The figure is available as [SVG](figures/B02_residuals.svg),
[vector PDF](figures/B02_residuals.pdf) and [400 dpi PNG](figures/B02_residuals.png).
The [editable journal draft](Maraval-R63-Journal-Draft.docx) adds the R63
method, results and limitations to the R62 Word draft.

From this directory, with Python 3 and matplotlib and python-docx installed:

```powershell
py -3 plot_residuals.py
py -3 build_manuscript.py --source ../R62/Maraval-Hydraulic-Threshold-Extended-IEEE.docx --figure figures/B02_residuals.png --output Maraval-R63-Journal-Draft.docx
```

The plot reads the published edge data. It shades stations 290–310 m to
identify the restricted reach. The figure compares diagnostic residuals,
which depend on the assumed transition coefficients and station-length proxy.
The Word draft retains the R62 formatting and needs author metadata and
target-journal review before submission.
