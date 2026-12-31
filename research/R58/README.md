# R58 - Longitudinal Hydraulic Profiles and Afflux

## Results

- Paired comparison scenarios: 192
- Solved restricted profiles: 80
- Unresolved profiles: 112
- Profile data rows: 4880
- Uniform-flow benchmark: PASS
- Unrestricted-channel equivalence: PASS
- Solved energy residuals: below 1e-6 m

## Reference 20 m opening

Q = 108.694 m3/s; Manning n = 0.035.

| Width loss (%) | Afflux (m) | Bridge depth (m) | Maximum velocity (m/s) |
|---:|---:|---:|---:|
| 0 | 0.483 | 1.569 | 3.464 |
| 10 | Unresolved | Unresolved | Unresolved |
| 25 | Unresolved | Unresolved | Unresolved |
| 40 | Unresolved | Unresolved | Unresolved |

## Numerical methodology

Steady one-dimensional standard-step energy balance.
Manning friction losses averaged over adjacent sections.
Local transition losses based on velocity head differences.
Subcritical roots located by scanning and bisection.
The downstream boundary is hypothetical normal depth.
All elevations are relative to an arbitrary datum.

## Limitations

The 600 m reach, rectangular sections, 30 m approach
width, 0.003 bed slope and bridge station are hypothetical.
The opening restriction is represented at one section.
Contraction and expansion coefficients are assumed.
Unresolved cases do not establish actual bridge failure.
No pressure flow, overtopping, hydraulic jump, pier drag
or surveyed floodplain geometry is represented.
The 1 m clearance calculation is a local depth allowance,
not a verified bridge soffit elevation.
This is not an independent HEC-RAS validation.
No design discharge or construction approval is established.

## Reproducibility

Run `python standard_step.py`.

- [Scenario summary](scenario_summary.csv)
- [Longitudinal profiles](longitudinal_profiles.csv)
- [Python source](standard_step.py)

## Publication figures

![R58_01_Water_Surface](R58_01_Water_Surface.png)

![R58_02_Afflux](R58_02_Afflux.png)

![R58_03_Energy_Grade](R58_03_Energy_Grade.png)

![R58_04_Velocity](R58_04_Velocity.png)

![R58_05_Backwater](R58_05_Backwater.png)
