# Maraval Water Treatment Plant Bridge Design

## Integrated Computational Hydrology, Hydraulic Modelling and Preliminary Engineering Design

**Technical Progress Report: 15 December 2026**

**Status: PRELIMINARY - NOT FOR CONSTRUCTION**

## 1. Research Objective

The project integrates computational hydrology, geospatial analysis,
hydraulic modelling and parametric engineering design to support the
development of a proposed bridge at the Maraval Water Treatment Plant.

The methodology establishes a reproducible computational framework
through which preliminary engineering assumptions can be progressively
replaced with verified field survey and geotechnical measurements.

## 2. Computational Achievements

| Parameter | Result |
|---|---:|
| Contributing catchment area | 13.1076 km2 |
| Exploratory discharge range | 40.402-167.050 m3/s |
| Extracted drainage cells | 36 |
| Connected candidate alignment cells | 36 |
| Candidate river reach | 1223.97 m |
| Regional elevation drop | 24.697 m |
| Regional profile gradient | 2.018% |
| Candidate survey cross-sections | 8 |
| Cross-section length | 200 m |
| Cross-sections with single river intersection | 8 |
| Intersecting cross-sections | 0 |
| Channel sensitivity cases | 324 |
| Bridge opening sensitivity cases | 144 |
| Total sensitivity cases | 468 |

The candidate river alignment was derived from raster drainage
connectivity and increasing flow accumulation.

All 36 drainage points were retained, with no ambiguous predecessor
or successor connections detected by the selected algorithm.

The alignment remains subject to imagery and field verification.
The regional DEM has a spatial resolution of 30 m and cannot resolve
survey-grade channel bathymetry.

The proposed crossing is approximately 14 m from the candidate
raster-derived alignment. This offset requires survey reconciliation.

## 3. Preliminary Hydraulic Design Basis

The uniform-flow hydraulic analysis uses Manning's equation:

Q = (1/n) * A * R^(2/3) * S^(1/2)

The following parameters are provisional engineering assumptions.

| Parameter | Trial value |
|---|---:|
| Channel bottom width | 10 m |
| Channel bank depth | 3 m |
| Channel side slope | 1.5H:1V |
| Manning roughness | 0.035 |
| Assumed energy slope | 0.010 |
| Trial bridge clear opening | 20 m |
| Alternative openings | 25 m and 30 m |
| Overall deck width | 7.5 m |
| Carriageway width | 6 m |
| Trial freeboard allowance | 1 m |
| Trial debris blockage | 20% |
| Intermediate piers | None |

These parameters do not represent verified site measurements
or approved design dimensions.

## 4. Parametric Hydraulic Results

| Discharge (m3/s) | Normal depth (m) | Velocity (m/s) | Water surface width (m) |
|---:|---:|---:|---:|
| 40.402 | 1.204 | 2.841 | 13.613 |
| 100.000 | 2.025 | 3.787 | 16.076 |
| 150.000 | 2.540 | 4.276 | 17.620 |
| 167.050 | 2.695 | 4.413 | 18.086 |

At the upper exploratory discharge of 167.05 m3/s:

- Normal flow depth: approximately 2.695 m.
- Mean channel velocity: approximately 4.413 m/s.
- Remaining assumed bank depth: approximately 0.305 m.
- Trial soffit above assumed bed: approximately 3.695 m.

The trial soffit includes an assumed 1 m freeboard allowance
above the calculated normal flow depth.

The calculation does not resolve bridge afflux, flow contraction,
downstream controls, floodplain conveyance, overtopping or scour.
Debris blockage is considered separately in opening sensitivity
screening.

The exploratory flows are not adopted design flood discharges.

## 5. Preliminary Bridge Configuration

A single-span bridge with a trial clear opening of 20 m and overall
deck width of 7.5 m is the initial computational design scenario.

Alternative openings of 25 m and 30 m will be evaluated during
subsequent hydraulic and structural design development.

Synthetic hydraulic geometry and survey verification templates
have been prepared for further model development.

Local execution of Phase 12C1 remains to be confirmed.

## 6. Research Significance

The methodology integrates:

- Python-based scientific computing.
- QGIS spatial analysis.
- Computational watershed delineation.
- HEC-HMS hydrological modelling.
- Automated candidate river alignment generation.
- Parametric hydraulic sensitivity analysis.
- Preliminary infrastructure design verification.
- Planned HEC-RAS hydraulic simulations.

The framework supports reproducible engineering analysis,
systematic sensitivity testing and future integration of
scientific artificial intelligence for infrastructure design
and resilience assessment.

## 7. Design Development Roadmap

| Phase | Activity | Status |
|---|---|---|
| 12B | Candidate spatial hydraulic geometry | Completed |
| 12C0 | Parametric hydraulic screening | Completed |
| 12C1 | Synthetic hydraulic geometry | Prepared |
| 12C2 | Preliminary HEC-RAS model | Pending |
| 12D | Hydraulic simulation and opening optimisation | Pending |
| 13A | Preliminary superstructure design | Pending |
| 13B | Structural loading and analysis | Pending |
| 14A | Abutment and retaining structure design | Pending |
| 14B | Scour and foundation analysis | Pending |
| 15 | Preliminary engineering drawings | Pending |
| 16 | Quantities and cost estimation | Pending |
| 17 | Survey and geotechnical data integration | Pending |
| 18 | Final engineering verification | Pending |

## 8. Validation and Limitations

- Survey geometry verified: FALSE.
- Vertical datum verified: FALSE.
- Flow direction encoding verified: FALSE.
- Native HEC-RAS simulations completed: 0.
- Structural capacity verified: FALSE.
- Approved for construction: FALSE.

Detailed site imagery, infrastructure coordinates, private GIS
datasets and survey registers are excluded from this public
research checkpoint.

Actual channel geometry, bridge approach levels, flood marks,
roughness, boundary conditions, geotechnical parameters and
scour conditions must be verified before final design adoption.

## 9. Evidence

Results are based on reported QGIS Python console outputs
for Phases 12B6A-D and 12C0.

Phase 12C0 reported 324 channel sensitivity cases and 144
bridge opening sensitivity cases.

Phase 12B6E terrain profile execution and Phase 12C1 local
execution remain unconfirmed.

Previous checkpoint:
[Hydraulic Readiness](Hydraulic_Readiness_Checkpoint_2026-12-15.md)

**Research status: COMPUTATIONAL SCREENING COMPLETE -
PRELIMINARY DESIGN DEVELOPMENT CONTINUING -
PHYSICAL VALIDATION OUTSTANDING.**
