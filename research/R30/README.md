# R30 — Preliminary profiles from the supplied plans

## Scope

This package digitises selected printed level labels from **MARAVAL WATER WORKS-Layout2 (3).pdf**, sheet 1. **MaravalWTP_Dec26_261209_093616(2).pdf** was used for location context. Its 0–100 m scale bar belongs to that map only. It supplies no vertical profile.

Layout2 states 1:500 and distances in metres. Its elevation-datum field is blank. The PDF page is 17 × 11 inches. Distances assume the stated scale applies at that page size with no rescaling. There is no independent survey control or calibration of the plan scale. The reference axes are approximate traces of the drawn road and river corridors. Neither is a surveyed alignment.

## Measurements and interpretation

- Scale conversion is 500 × 0.0254 / 72 = 0.17639 m per displayed PDF point.
- One thick bridge-edge line measures approximately 15.0 m in plan. The perpendicular separation of the two drawn edge lines is approximately 3.3 m. These are digitised line measurements, not verified span, bearing centres or usable deck width.
- The profiles show selected **printed annotations** projected onto approximate axes. The centre of each text label is used as a position proxy. Labels can be offset from their actual surveyed points, and the CSV offset is the distance from the text centre to the reference axis, not survey accuracy.
- The road view may mix opposite edges and adjacent features. The river view includes labels near the corridor whose physical meaning is unverified. No channel-bed profile, water level, bridge soffit level or flood level has been established.
- Overlapping labels near the bridge and unclear labels at the gate were omitted. No elevations were invented or interpolated. Printed precision does not establish survey accuracy.
- The start of each axis defines local station zero. These stations have no established relationship to survey chainage. The river axis direction does not establish flow direction.

## Files

| File | Contents |
| --- | --- |
| Maraval_R30_Preliminary_Profiles.pdf | Plan reference and two preliminary label profiles |
| 01_plan_reference.png | Approximate axes and numbered label positions |
| 02_road_profile.png | Road label profile |
| 03_river_profile.png | River corridor label profile |
| label_observations.csv | Manually transcribed labels and text-centre coordinates |
| road_label_profile.csv | Projected road labels and offsets |
| river_label_profile.csv | Projected river labels and offsets |
| reference_axes.json | Approximate reference axes in displayed PDF points |
| build_profiles.py | Recreates the figures and derived CSVs |
| site_section.html | Section for the project landing page |

## Reproduce

Install Python 3 and matplotlib, then run from this folder:

    python -m pip install matplotlib
    python build_profiles.py

The script uses the recorded observations. It does not extract or validate survey data from the source PDFs. Source PDFs are excluded from this package.

## Required before engineering use

Obtain a survey with a defined horizontal reference and vertical datum, control points, road centreline and edges, bank and bed cross-sections, and existing bridge and utility levels. Confirm whether the historical drawing corresponds to current conditions. Establish section locations and survey chainage, then prepare actual longitudinal and transverse ground profiles. Use verified hydraulic and structural inputs and obtain qualified independent review.

PRELIMINARY — NOT FOR DESIGN OR CONSTRUCTION.
