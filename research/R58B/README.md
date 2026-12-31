# R58B - Hydraulic Control and Solver Diagnostics

## Research objective

Investigate unresolved subcritical hydraulic simulations
using the original R58A energy equation, boundary
conditions and an enhanced numerical root search.

## Reproducibility

- Original scenarios: 144
- Original solver status reproduction: PASS
- Resolved paired scenarios: 41
- Unresolved paired scenarios: 103

## Diagnostic findings

| Diagnostic category | Cases |
|---|---:|
| no root detected positive residual | 103 |
| resolved | 41 |

## Hydraulic interpretation

For a rectangular channel, critical depth is
calculated from discharge and effective width.
Minimum specific energy equals 1.5 times
critical depth.

These theoretical quantities describe the local
minimum-energy condition. They do not independently
establish actual bridge choking.

The enhanced root search examines the failed local
energy equation over a finite subcritical depth range.
Sampled extrema are refined using numerical optimization.

An additional root is a candidate local solution.
It does not establish a recovered complete profile.

No detected root is not mathematical proof that
no physical solution exists.

## Machine-learning preparation

The candidate dataset contains pre-simulation
hydraulic parameters and solver-resolution labels.

The classification target is numerical resolution,
not bridge safety or confirmed hydraulic choking.

Conditional afflux is retained only for resolved cases.
Post-solution diagnostic variables are excluded from
the candidate machine-learning feature set.

Scenario ID must not be used as a predictor.
The regression target must not be used as a
classification predictor, or vice versa.

The 144 cases constitute a small synthetic dataset.
Grouped validation and additional independent
experiments are necessary before model generalization.

## Limitations

All geometry remains hypothetical.
Mixed-flow transitions, pressure flow, overtopping
and hydraulic jumps are not simulated.

The diagnostic search is finite and numerical.
Independent HEC-RAS benchmarking remains outstanding.

No engineering approval or actual bridge capacity
is established by these experiments.

## Research data

- [Hydraulic diagnostics](hydraulic_diagnostics.csv)
- [Diagnostic summary](diagnostic_summary.csv)
- [PyCaret candidate dataset](pycaret_candidate_dataset.csv)
- [Python source](diagnostics.py)

## Reproducibility command

`python research/R58B/diagnostics.py`

## Figures

![R58B_01_Diagnostics](R58B_01_Diagnostics.png)

![R58B_02_Critical_Depth](R58B_02_Critical_Depth.png)

![R58B_03_Minimum_Energy](R58B_03_Minimum_Energy.png)

![R58B_04_Resolution_Map](R58B_04_Resolution_Map.png)

![R58B_05_Energy_Residuals](R58B_05_Energy_Residuals.png)
