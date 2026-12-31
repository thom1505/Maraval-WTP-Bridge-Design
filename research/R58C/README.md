# R58C - Independent HEC-RAS Benchmark Preparation

## Verification status

Python reference simulations: GENERATED.

HEC-RAS simulations: NOT RUN.

Independent model agreement: NOT ESTABLISHED.

## Objective

Compare equivalent synthetic one-dimensional
hydraulic models using consistent geometry,
discharge, roughness and boundary conditions.

## Benchmark scenarios

| Case | Discharge | Opening | Width loss | Manning n | Python status |
|---|---:|---:|---:|---:|---|
| B01 | 108.694 | 30 | 0% | 0.035 | solved |
| B02 | 108.694 | 20 | 0% | 0.035 | solved |
| B03 | 108.694 | 15 | 0% | 0.035 | unresolved_at_310.00m |
| B04 | 108.694 | 25 | 0% | 0.035 | solved |
| B05 | 108.694 | 20 | 25% | 0.035 | unresolved_at_310.00m |
| B06 | 146.911 | 20 | 40% | 0.035 | unresolved_at_310.00m |
| B07 | 75.366 | 20 | 0% | 0.035 | solved |
| B08 | 108.694 | 20 | 0% | 0.025 | unresolved_at_310.00m |
| B09 | 108.694 | 20 | 0% | 0.045 | solved |
| B10 | 108.694 | 20 | 0% | 0.035 | solved |

## HEC-RAS modelling protocol

1. Create a new steady-flow project in SI units.
2. Define one river and one reach.
3. Enter cross-sections from the supplied geometry tables.
4. Maintain river stations decreasing downstream.
5. Enter the station-elevation coordinates.
6. Enter reach lengths, bank stations and roughness.
7. Apply contraction and expansion coefficients.
8. Apply the specified discharge.
9. Use the specified downstream water surface.
10. Compute the subcritical steady-flow profile.
11. Export water surface, velocity and energy results.
12. Compare using compare_hecras.py.

The CSV files are neutral geometry exchange tables.
They are not native HEC-RAS project or geometry files.
Manual geometry entry or a verified import workflow
is required.

Repeated horizontal station coordinates represent
vertical walls. Confirm their treatment in HEC-RAS.
Any necessary geometry adjustment must be documented.

## Comparison requirements

Begin with B01, the uniform-channel analytical control.
Then run B02, the reference 20 m opening.

Compare the same physical cross-sections.
Use the same velocity and energy definitions.
HEC-RAS conveyance and velocity weighting may differ
from the simplified Python formulation.

Retain all warnings and computational messages.
Do not treat automatically substituted critical depths
as equivalent converged subcritical solutions.

For mixed-flow investigation, additional upstream
boundary conditions and a separate documented plan
are required.

## Limitations

The benchmark geometry is synthetic.
The restriction is not a detailed bridge structure.
The model has no verified site elevation datum.
Cross-model agreement is not field validation.

## Data

- [Benchmark cases](benchmark_cases.csv)
- [Cross-section metadata](cross_section_metadata.csv)
- [Station elevations](station_elevation_points.csv)
- [Flow conditions](steady_flow_conditions.csv)
- [Python reference profiles](python_reference_profiles.csv)
- [HEC-RAS results template](hecras_results_template.csv)
- [Comparison program](compare_hecras.py)

## Reference figures

![Reference profiles](R58C_01_Reference_Profiles.png)

![Benchmark geometry](R58C_02_Benchmark_Geometry.png)