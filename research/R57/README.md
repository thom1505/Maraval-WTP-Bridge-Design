# R57 - Hydraulic Geometry and Energy Balance

## Computational results

- Normal-depth scenarios: 720
- Conditional energy-balance scenarios: 2160
- Bracketed conditional solutions: 2160
- Unresolved conditional cases: 0
- Flow regime counts: {'subcritical': 720, 'supercritical': 0, 'near-critical': 0}
- Numerical residual checks: PASS
- Rectangular critical-depth benchmark checks: PASS

## Reference sensitivity case

Q = 108.694 m3/s; n = 0.035; slope = 0.003;
side slope = 1H:1V. All geometry is hypothetical.

| Width (m) | Normal depth (m) | Critical depth (m) | Velocity (m/s) | Froude |
|---:|---:|---:|---:|---:|
| 15 | 2.509 | 1.683 | 2.474 | 0.533 |
| 20 | 2.119 | 1.410 | 2.319 | 0.532 |
| 25 | 1.855 | 1.224 | 2.182 | 0.529 |
| 30 | 1.662 | 1.089 | 2.066 | 0.525 |

## Methodology

Manning uniform-flow equation, trapezoidal channel
geometry, critical-flow condition and numerical bisection.
Velocity head coefficient is assumed equal to one.
Approach bottom width is assumed to be 1.5 times opening width.
The opening normal depth is imposed as a trial condition.
Bed elevations are assumed equal in the local energy balance.

## Limitations

The model is not a calibrated HEC-RAS simulation.
Conditional depth differences are not verified bridge afflux.
The reference case is not an adopted design flood.
Trapezoidal bottom width is not necessarily equivalent
to the actual clear bridge opening.
No pressure flow, overtopping, hydraulic jump, reach
friction, floodplain routing or debris drag is modelled.
The calculation does not establish safe freeboard.
No surveyed elevations were invented or modified.

## Data and reproducibility

- [Normal-depth dataset](normal_depth_scenarios.csv)
- [Energy-balance dataset](energy_balance_scenarios.csv)
- [HEC-RAS requirements](hecras_data_requirements.csv)
- [Python source](hydraulic_geometry.py)
- [Web report](index.html)

Run: `python hydraulic_geometry.py`

## Figures

![R57_01_Roughness](R57_01_Roughness.png)

![R57_02_Specific_Energy](R57_02_Specific_Energy.png)

![R57_03_Contraction](R57_03_Contraction.png)

![R57_04_Flow_Regime](R57_04_Flow_Regime.png)
