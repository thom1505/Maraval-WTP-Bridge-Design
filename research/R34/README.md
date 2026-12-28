# R34 — Vertical alignment and freeboard sensitivity

The surveying team reportedly uses mean sea level (MSL) for elevations. The supplied Layout2 sheet leaves the elevation-datum field blank. Obtain the named vertical datum, benchmark identifier, level and control record before combining survey and hydraulic levels. Cassini is the sheet's horizontal grid reference.

## Purpose

This is an illustrative calculation to identify the information needed to set a bridge level. No water levels in this revision are observed, predicted or approved flood levels. The numbers 16.5, 18.0, 19.5 and 21.0 m are synthetic scenarios on an assumed common MSL reference. Trial freeboards of 0.5, 1.0 and 1.5 m are sensitivity values, not governing requirements. R32's 1.4 m slab-plus-girder depth is a trial dimension. Confirm the lowest obstruction, pavement build-up and actual section.

For each scenario the minimum structural slab top is water elevation + trial freeboard + trial structural depth. The soffit is slab top minus depth. Straight approach grades use 10, 20 or 30 m imposed horizontal runs. The left grade is 100 × (top − left proxy)/run and the right grade is 100 × (right proxy − top)/run. Grades are signed in the left-to-right direction.

The proxy elevations 17.532 and 17.663 m are printed labels 4 and 7 in R30. Their text-centre projections are not surveyed road tie points. For illustration only, the calculation places those elevations at independently imposed approach lengths. It does not use their projected positions as actual tie stations. No road profile, ground surface or approved grade is established.

## Example

At hypothetical water 18.0 m and trial freeboard 1.0 m, the trial slab top is 20.4 m and soffit is 19.0 m. At an imposed 20 m run, the proxy grades are +14.34% and −13.685%. These results flag a need to investigate the alignment and available land. They do not establish actual site grades or compliance. The diagram uses a level 15 m trial span and straight approaches. It excludes vertical curves, sight distance and drainage.

## Reproduce

From this folder run `python vertical_alignment.py` and `python -m unittest test_vertical_alignment.py`. The calculation reads `../R30/road_label_profile.csv`. Install matplotlib and run `python build_figures.py` to regenerate the SVGs and three-page review PDF.

## Next decisions

1. Obtain survey control and surveyed road tie points, alignment, river sections and benchmark records.
2. Establish the design flood, model water levels and scour, and confirm required freeboard with the asset owner.
3. Coordinate deck and soffit levels with bearings, structural depth, drainage, approach lengths, vertical curves and sight distance.
4. Have the responsible engineers independently review the integrated design before selecting or issuing a construction arrangement.

**Preliminary research only. Not for construction or design approval.**
