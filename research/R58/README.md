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

## Hydraulic Modelling Methodology

### Hydraulic formulation

A steady-state, one-dimensional hydraulic model was developed
using the standard-step method to calculate longitudinal water
surface profiles along a hypothetical 600 m river reach.

The model applies conservation of energy between successive
cross-sections to evaluate changes in flow depth, velocity
and hydraulic energy.

### Friction and transition losses

Friction losses were calculated using Manning's equation,
with the average friction slope between adjacent cross-sections
used to estimate energy losses over each computational interval.

Additional contraction and expansion losses were estimated
from changes in velocity head. Assumed contraction and
expansion coefficients of 0.3 and 0.5, respectively, were
applied to represent local hydraulic losses.

### Numerical solution

The nonlinear energy equation was solved using numerical
root scanning and the bisection method.

Calculations proceeded upstream from the downstream boundary
under subcritical flow conditions.

Numerical consistency was assessed using energy-balance
residuals, a uniform-flow benchmark and comparisons between
equivalent unrestricted channel configurations.

Scenarios without a valid subcritical solution were classified
as unresolved rather than assigned estimated results.

### Boundary conditions and reference elevations

Normal depth, calculated using Manning's equation, was
adopted as the hypothetical downstream boundary condition.

The model uses a relative vertical reference datum.
Calculated water surface elevations cannot be interpreted
directly as elevations above mean sea level.

### Bridge opening and afflux assessment

Restricted and unrestricted channel configurations were
compared under equivalent discharge, roughness and
downstream boundary conditions.

Conditional bridge afflux was calculated as the difference
between corresponding upstream water surface elevations.

The analysis examined hydraulic sensitivity to bridge
opening width, effective width reduction and channel roughness.

## Model Limitations

The model represents a preliminary numerical investigation
rather than a calibrated, site-specific hydraulic assessment
of the Maraval River.

### Channel geometry

The model assumes a 600 m rectangular river reach, a 30 m
approach channel width and a longitudinal bed slope of 0.003.

These parameters have not been established from verified
field measurements.

### Bridge representation

The bridge restriction is represented through a reduction
in effective channel width at a single computational section.

Detailed abutment geometry, pier effects and deck interaction
are not included.

### Boundary conditions

The downstream normal-depth condition is hypothetical
and has not been validated against observed river stages.

### Flow regime

The numerical solution is restricted to subcritical,
steady-state flow.

Supercritical transitions, hydraulic jumps, pressure flow
and overtopping are not explicitly represented.

### Obstruction modelling

Effective width reduction provides a simplified representation
of potential blockage.

Debris accumulation, debris drag and changing obstruction
geometry are not explicitly simulated.

### Vertical datum

Model elevations are relative and have not been reconciled
with the verified survey datum.

### Calibration and validation

Independent comparison with HEC-RAS and observed flood
conditions remains outstanding.

### Engineering applicability

Calculated depths, velocities, afflux and clearance allowances
are conditional research outputs.

They do not establish approved design flood elevations,
safe bridge freeboard, scour protection requirements
or structural adequacy.

### Research contribution

Despite these limitations, the model provides a reproducible
analytical framework for investigating the sensitivity of
bridge hydraulic performance to uncertain channel geometry
and flow conditions.

Its principal value is in preliminary design screening,
comparative analysis and identifying priorities for further
field investigation.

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
