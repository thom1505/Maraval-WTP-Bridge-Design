# Maraval WTP Bridge Design
## Hydraulic Engineering Progress - 16 December 2026

STATUS: PRELIMINARY COMPUTATIONAL ANALYSIS
PHYSICAL SURVEY VALIDATION OUTSTANDING
NOT FOR DESIGN OR CONSTRUCTION

## Completed Development

- Hydrological catchment analysis: 13.1076 km2.
- Longest drainage flow path: 7.33 km.
- Preliminary rainfall and flood discharge analysis.
- Independent Python hydraulic screening.
- Native HEC-RAS 7.0.2 steady-flow modelling.
- Subcritical and mixed-flow regime comparison.
- Floodplain geometry sensitivity analysis.
- Automated HDF hydraulic result extraction.
- Native computation diagnostic inventory.
- Preliminary hydraulic warning interpretation.

## Native Hydraulic Simulations

Four native plans completed:

1. Original 30 m geometry - subcritical.
2. Original 30 m geometry - mixed flow.
3. Extended 50 m geometry - mixed flow.
4. Extended 90 m geometry - mixed flow.

Each plan contains 12 cross-sections and four
exploratory flow profiles.

Total distinct hydraulic records: 192.

## Phase 12D2H - Regime Comparison

- Hydraulic records: 96.
- Paired comparisons: 48.
- Maximum water surface difference: 0.178968 m.
- Maximum discharge discrepancy: 0.000042725 m3/s.
- Subcritical critical-depth matches: 36.
- Mixed-flow critical-depth matches: 0.
- Source integrity: PASS.

Critical-depth matching is not sufficient by itself
to establish the correct hydraulic regime.

## Phase 12D2K - Floodplain Sensitivity

144 mixed-flow hydraulic records extracted.

Bridge approach results at synthetic RS 605:

| Flow m3/s | Depth 30m | Depth 50m | Depth 90m |
|---:|---:|---:|---:|
| 40.402 | 1.8159 | 1.8160 | 1.8160 |
| 100.000 | 2.8364 | 2.8364 | 2.7610 |
| 150.000 | 3.2908 | 3.2739 | 3.0672 |
| 167.050 | 3.4192 | 3.4021 | 3.1499 |

Channel velocities in m/s:

| Flow m3/s | 30m | 50m | 90m |
|---:|---:|---:|---:|
| 40.402 | 3.2640 | 3.2640 | 3.2640 |
| 100.000 | 4.2816 | 4.2752 | 4.1817 |
| 150.000 | 4.8262 | 4.8266 | 4.5515 |
| 167.050 | 5.0006 | 4.9818 | 4.6758 |

Artificial endpoint exceedances:

- 30 m geometry: 36.
- 50 m geometry: 0.
- 90 m geometry: 0.

Channel bank exceedances: 36 per model.

Discharge consistency: PASS.
Geometry width verification: PASS.
Source integrity: PASS.

The 50 m geometry is retained as the provisional
synthetic working model. The 90 m geometry is
retained for sensitivity analysis.

Neither geometry represents surveyed river dimensions.

## Phase 12D2L - Native Diagnostics

Native profile names Q1-Q4 verified.

Successful computation messages confirmed for
all three mixed-flow models.

Native Froude datasets were not located through
the initial HDF diagnostic search.

COM automation returned Subscript out of range.
Native GUI computations completed successfully.

## Phase 12D2L-R1 - Hydraulic Warnings

Native warning review identified energy losses
greater than approximately 0.3 m between
consecutive cross-sections for profile Q1.

Visible affected river stations:

1080, 840, 720, 660, 580, 540, 480, 360.

Original maximum section spacing: 240 m.
Synthetic longitudinal bed slope: 0.01.

The warnings warrant section-spacing sensitivity
testing. They do not independently prove that the
hydraulic solutions are invalid.

Complete warning review for Q1-Q4 remains pending.

The latest 50 m recomputation completed successfully
but has not yet been numerically reconciled against
the earlier extracted results.

## RESTART POINT - PHASE 12D2M

1. Export native hydraulic warnings for Q1-Q4.
2. Preserve the original 50 m model.
3. Generate a separate refined geometry with
   maximum cross-section spacing of 20 m.
4. Create new plan:
   Mixed Flow 50m Refined 20m
   Short identifier: W50D20.
5. Execute native HEC-RAS computation.
6. Compare refined and original hydraulic results.
7. Generate 10 m spacing sensitivity model.
8. Assess numerical convergence.
9. Test boundary slope and Manning roughness.
10. Introduce preliminary bridge alternatives.

## Subsequent Bridge Development

Trial clear-span alternatives:

- 10 m.
- 13 m.
- 15 m.
- 20 m.

Subsequent assessments:

- Bridge afflux.
- Hydraulic opening capacity.
- Soffit and freeboard sensitivity.
- Flow regime and velocity.
- Structural analysis.
- Scour and foundation assessment.
- Engineering drawings and quantities.

## Validation Status

Native computational framework: FUNCTIONAL.
Floodplain sensitivity comparison: COMPLETE.
Detailed hydraulic warning review: PARTIAL.
Cross-section spacing convergence: PENDING.
Physical survey validation: OUTSTANDING.
Design discharge adoption: OUTSTANDING.
Approved for construction: FALSE.

This public checkpoint excludes private GIS data,
site imagery, precise geographic coordinates
and raw native project files.

All model dimensions and discharges remain
exploratory until physically validated.
