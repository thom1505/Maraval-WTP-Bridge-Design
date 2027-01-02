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