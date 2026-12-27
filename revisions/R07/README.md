# Maraval WTP bridge — R07 model preparation

**Conceptual study only. Not for construction or design approval.**

## What is included

- A reproducible idealised contraction-energy screen for 36 R05 hypothetical
  hydrographs, four trial openings and three assumed approach widths.
- A 432-row output table, the R05 peak-flow input summary and unit tests.
- Blank survey and bridge-geometry templates for later verified inputs.
- A proposed HEC-RAS workflow below. No HEC-RAS project or surveyed geometry
  has been created or run.

## Evidence and limitations

The supplied WASA Layout2 PDF shows the access road and river at a labelled
scale of 1:500. The drawing copy is identical to the earlier one. It does not
provide a confirmed vertical datum or surveyed channel sections. The R04
terrain outlet level (52.24 m) and apparent labels near the crossing
(approximately 17–19 m) may refer to different locations or features.
Do not combine them without checking the survey reference and locations.

The R04 20 m opening is a trial value. The 15, 25 and 30 m alternatives are
also trials. No surveyed bridge width, soffit level or deck level is established.
R05 peaks come from hypothetical uniform storms and an uncalibrated model.
No return periods are assigned.

## Reproduce

From this folder, run

    python screening.py
    python -m unittest test_screening.py

Only the Python standard library is required.

## Screening method

For each R05 peak Q, an assumed rectangular approach width of 30, 40 or 50 m
is assigned. Uniform approach depth is calculated with Manning's equation
using the R04 assumptions n = 0.035 and energy slope = 0.005. These approach
widths are sensitivity inputs, not survey measurements.

For a rectangular opening of width b at the same bed elevation, the
lossless minimum specific energy is 1.5 × [(Q/b)^2/g]^(1/3), with g = 9.81 m/s².
The reported margin is approach specific energy minus this minimum.
A negative margin means the assumed approach state cannot supply the
required minimum energy in this idealised comparison. A positive margin
does not establish adequate bridge capacity. Neither value predicts afflux,
water level, freeboard or scour.

The calculation omits actual cross-section shape, bridge losses, tailwater,
bed elevation changes, flow skew, debris and road overtopping. It provides
no basis for selecting a final opening. No structural or foundation design
has been verified.

## Illustrative reference case

R05 reference CN, 150 mm over 120 minutes, Q = 230.09 m³/s. With the assumed
40 m rectangular approach, normal depth is 1.944 m and specific energy is
2.390 m. These are relative to an assumed common bed, not site elevations.

| Trial opening | Minimum throat energy | Energy margin |
| --- | ---: | ---: |
| 15 m | 4.326 m | -1.935 m |
| 20 m | 3.571 m | -1.180 m |
| 25 m | 3.077 m | -0.687 m |
| 30 m | 2.725 m | -0.335 m |

The negative margins in this constructed example show why a fixed
uniform-flow approach cannot establish the bridge water level. They do not
show that any actual Maraval opening fails.

## Prepare the hydraulic model

1. Confirm the crossing position against the original survey/CAD and the
   catchment outlet. Establish horizontal coordinates, vertical datum and
   benchmark. Do not use the DEM outlet as the bridge bed elevation.
2. Populate section_survey_template.csv with surveyed points, ordered from
   left to right looking downstream. Add rows per section. The section IDs
   are proposed roles only. Locate and space sections using site geometry.
   Add sections as needed to describe the contraction and expansion reaches.
3. Populate bridge_geometry_template.csv from verified geometry. Define the
   chainage origin, station convention and skew convention. Add deck/road
   profiles, abutment geometry, structure length and overtopping details.
4. Build the reach and bridge in HEC-RAS using the verified survey. Set
   downstream boundary conditions from evidence. Test roughness, blockage,
   skew, tailwater and alternative openings, and inspect upstream levels,
   flow regimes and road overtopping.
5. Obtain local rainfall intensity-duration-frequency data and calibration
   evidence. Agree design/check events, climate allowances and governing
   local standards with the client and responsible engineer.
6. Complete scour, channel stability, geotechnical and structural checks
   before approving any span, deck elevation or foundation arrangement.

The CSV templates are working sheets and cannot be imported directly as a
complete HEC-RAS project.

## Reference

USACE HEC-RAS 6.5, Bridges and Culverts
https://www.hec.usace.army.mil/confluence/rasdocs/rasum/6.5/entering-and-editing-geometric-data/bridges-and-culverts

This is modelling guidance. The applicable Trinidad and Tobago design
requirements remain to be confirmed.
