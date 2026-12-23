# Maraval WTP bridge — Revision 04

Preliminary screening only; not for construction. Source: WASA plan showing access road and river, scale 1:500. Original drawing and detailed extracts withheld from this public release pending publication clearance.

## Design basis
Catchment area 13.1076 km²; longest flow path 7330 m; DEM headwater 642.65 m and outlet 52.24 m. Survey datum unresolved; apparent drawing levels near crossing approximately 17–19 m. Earlier calibrated plan estimates of bridge edges 12.0–12.2 m and end segments 2.7–2.9 m are conditional, not clear span measurements.

Trial single-span bridge: 20 m opening, alternatives 15, 25 and 30 m; 7.5 m overall deck; 1 m freeboard; five prestressed girders, nominal 1.2 m girder depth and 0.2 m deck. No intermediate piers. Structural assumptions not verified. Permanent line load estimate 116.6875 kN/m (deck 37.5, girders 56.25, surfacing 12.9375, barriers 10); global simply supported moment 5834.375 kNm for assumed 20 m support span. No traffic or ultimate load checks. Wearing surface thickness 75 mm is additional to nominal structural depth; model deck height excludes it.

## Reproducible screening
Run `python screening.py`. Rational method Q=0.278 C i A; rectangular Manning normal depth, n=0.035 and energy slope 0.005. Hypothetical rainfall intensities and coefficients, climate uplift 0/20/40 percent. No return periods assigned. Kirpich estimate printed by script supersedes earlier 48-minute estimate. No bridge losses, skew, backwater, debris, or scour simulated. Prior runoff depths require consistent CN verification before use.

## Next stage
Verify survey datum, cross sections, soffit, catchment outlet, local IDF and flood records; develop calibrated HEC-HMS hydrographs and HEC-RAS bridge alternatives; assess 25/50/100/200-year floods, scour, geotechnical conditions, road overtopping and structural load combinations. Confirm governing standards with client. No HEC-HMS or HEC-RAS run has been performed.
