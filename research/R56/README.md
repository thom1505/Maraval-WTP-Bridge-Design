# R56 - Bridge Opening and Hydraulic Energy Sensitivity

## Purpose

Evaluate the sensitivity of idealised rectangular hydraulic
openings to discharge and assumed effective width loss.

## Methods

- Five exploratory discharges.
- Four nominal bridge openings.
- Four effective width loss scenarios.
- 80 deterministic simulations.
- Critical depth: yc = (Q^2 / (g*b^2))^(1/3).
- Minimum specific energy: Emin = 1.5*yc.
- All analytical Froude consistency checks passed.

## Reference discharge: 108.694 m3/s

| Opening (m) | Width loss (%) | Critical depth (m) | Energy (m) | Velocity (m/s) |
|---:|---:|---:|---:|---:|
| 15 | 0 | 1.749 | 2.624 | 4.142 |
| 15 | 10 | 1.877 | 2.815 | 4.291 |
| 15 | 25 | 2.119 | 3.179 | 4.559 |
| 15 | 40 | 2.459 | 3.688 | 4.911 |
| 20 | 0 | 1.444 | 2.166 | 3.764 |
| 20 | 10 | 1.549 | 2.324 | 3.898 |
| 20 | 25 | 1.749 | 2.624 | 4.142 |
| 20 | 40 | 2.030 | 3.045 | 4.462 |
| 25 | 0 | 1.244 | 1.867 | 3.494 |
| 25 | 10 | 1.335 | 2.002 | 3.619 |
| 25 | 25 | 1.507 | 2.261 | 3.846 |
| 25 | 40 | 1.749 | 2.624 | 4.142 |
| 30 | 0 | 1.102 | 1.653 | 3.288 |
| 30 | 10 | 1.182 | 1.773 | 3.405 |
| 30 | 25 | 1.335 | 2.002 | 3.619 |
| 30 | 40 | 1.549 | 2.324 | 3.898 |

## Research figures

![Opening sensitivity](R56_01_Opening_Sensitivity.png)

![Energy threshold](R56_02_Energy_Threshold.png)

![Velocity sensitivity](R56_03_Velocity_Sensitivity.png)

## Reproducibility

Run `python hydraulic_sensitivity.py`.

[Complete simulation dataset](critical_energy_sensitivity.csv)

## Limitations

This is an analytical sensitivity experiment, not a calibrated
HEC-RAS bridge model. Width loss is an idealised obstruction
proxy and does not represent debris geometry or drag losses.
Critical depth is not a predicted flood elevation.
The Froude check verifies internal analytical consistency only.
Discharges are exploratory, not approved design floods.
Survey geometry, afflux, tailwater, freeboard, scour and
structural adequacy remain unverified.

## Journal research contribution

The dataset establishes analytical benchmarks for subsequent
hydraulic model comparison and grouped machine-learning validation.
Machine learning should be assessed against analytical baselines
and must not be presented as independent physical validation.
