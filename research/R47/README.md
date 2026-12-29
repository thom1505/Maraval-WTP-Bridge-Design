# R47 — Bridge opening geometry and clearance

**Geometric screening only. No Maraval flood stage or bridge clearance is established.**

## Method

The program accepts a bed line and a soffit line in the same horizontal station system and vertical datum. The soffit endpoints define the opening limits. At each externally supplied horizontal water level, it integrates the positive depth between the bed and the lower of water level or soffit. Segment crossings are split before integration. It also reports the uncapped area, the difference between these areas, the minimum soffit elevation minus water level, and the width where the level touches or exceeds the soffit over an open bed.

The minimum clearance is taken over the entire specified soffit, including any dry portions. The contact width is a geometric indication only. An optional road crest margin is the supplied crest elevation minus the water level. The program does not compute overtopping discharge, pressure flow, head loss, flood levels, scour or structural capacity.

## Inputs

Copy `templates/opening.json` and supply the following in metres.

- `vertical_datum` and `source` identify the common datum and the surveyed geometry and water-level sources.
- `bed` and `soffit` are arrays of [station, elevation] pairs in increasing station order. The bed must cover the entire opening. Use a section normal to the intended flow direction or have the projection and skew treatment reviewed.
- `stage_m` is a list of externally determined water elevations in the same datum.
- `road_crest_m` is optional. Use the relevant surveyed road low point when applicable.

The inputs require review of the actual abutment faces, low chord, bed section and controlling road crest. The Layout2 printed labels do not supply these complete lines. Do not substitute the R30 label profile for a surveyed bed section.

## Reproduce

    python research/R47/opening_geometry.py --input research/R47/synthetic/opening.json --out synthetic_results.csv
    python -m unittest discover -s research/R47 -v
    python research/R47/build_figure.py

The example is entirely synthetic. At the synthetic 3.75 m level, the minimum soffit margin is −0.25 m and the geometric open area is 31.875 m². These values have no site-design meaning. The tests check rectangular and sloping sections, crossing lines, touching and dry conditions, and invalid inputs.

## Further analysis

Use a bridge-capable hydraulic model with verified geometry, design flows and boundary conditions to determine water levels and assess low flow, pressure flow and overtopping. Review results with the responsible bridge and hydraulic engineers. The USACE HEC-RAS bridge documentation describes separate hydraulic treatments for these conditions.

Reference https://www.hec.usace.army.mil/confluence/rasdocs/rasum/6.1/entering-and-editing-geometric-data/bridges-and-culverts/bridge-hydraulic-computations
