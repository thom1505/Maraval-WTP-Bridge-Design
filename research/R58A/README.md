# R58A - Numerical Verification and Uncertainty

## Executive summary

- Mesh comparisons: 64
- Solved mesh comparisons: 26
- Individual sensitivity tests: 28
- Solved sensitivity tests: 21
- Combined uncertainty cases: 144
- Solved combined cases: 41
- Analytical verification checks: 8 PASS

## Reference 20 m opening

Q = 108.694 m3/s; n = 0.035.

| Nominal spacing (m) | Afflux at 280 m (m) | Difference from finest mesh (m) | Status |
|---:|---:|---:|---|
| 2.5 | 0.4897 | 0.0000 | solved |
| 5 | 0.4981 | 0.0084 | solved |
| 10 | 0.5151 | 0.0253 | solved |
| 20 | 0.5151 | 0.0253 | solved |

## Hydraulic methodology

A steady-state one-dimensional standard-step model
calculates water surface elevations using Manning
friction and local velocity-head transition losses.

The hypothetical bridge restriction occupies stations
290 to 310 m. Its limits are retained in every mesh.
The 20 m longitudinal restriction length is an
experimental assumption, not a surveyed bridge dimension.

Afflux is evaluated at a fixed station of 280 m
to permit comparisons across computational meshes.

## Interpretation of convergence

The finest tested spacing is used as a numerical
comparison reference, not as an exact solution.
The mesh contains fixed additional stations and is
therefore not uniformly spaced throughout the reach.
The discrete representation of abrupt width changes
also remains sensitive to adjacent section spacing.
These results constitute a mesh-sensitivity study,
not proof of formal asymptotic convergence.

## Uncertainty assessment

The combined experiment varies discharge, roughness,
downstream depth and effective width loss.
The resulting envelope is conditional on selected
parameter values and is not a probabilistic confidence interval.

## Relationship to R58

Original R58 results are retained separately.
R58A uses a revised restriction representation.
Differences between R58 and R58A cannot be attributed
solely to numerical resolution.

## Engineering limitations

All geometry and boundary conditions are hypothetical.
The model does not establish actual flood elevations,
approved bridge capacity or safe freeboard.
No pressure flow, overtopping or hydraulic jump is modelled.
Unresolved cases are retained without fabricated values.
Independent HEC-RAS benchmarking and field validation
remain outstanding.

## Reproducibility

- [Python source](verification.py)
- [Verification checks](verification_checks.csv)
- [Mesh convergence](mesh_convergence.csv)
- [Parameter sensitivity](parameter_sensitivity.csv)
- [Combined uncertainty](combined_uncertainty.csv)

Run `python verification.py`.

## Research figures

![R58A_01_Mesh_Convergence](R58A_01_Mesh_Convergence.png)

![R58A_02_Uncertainty_Envelope](R58A_02_Uncertainty_Envelope.png)

![R58A_Sensitivity_q](R58A_Sensitivity_q.png)

![R58A_Sensitivity_opening](R58A_Sensitivity_opening.png)

![R58A_Sensitivity_blockage](R58A_Sensitivity_blockage.png)

![R58A_Sensitivity_n](R58A_Sensitivity_n.png)

![R58A_Sensitivity_boundary](R58A_Sensitivity_boundary.png)

![R58A_Sensitivity_kc](R58A_Sensitivity_kc.png)

![R58A_Sensitivity_ke](R58A_Sensitivity_ke.png)
