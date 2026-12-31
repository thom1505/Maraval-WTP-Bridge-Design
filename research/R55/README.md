# R55 | Can one vertical shift reconcile the Maraval profiles?

[Interactive comparison](https://thom1505.github.io/Maraval-WTP-Bridge-Design/#r55-reconciliation) · [Survey records request](field_request.md) · [Matched labels](R37_symbol.csv) · [Alternative placement](R54_crossing.csv) · [Sensitivity tests](sensitivity.csv)

**Decision.** Keep the two height sources separate. The 21 original label positions sample only seven GLO-30 cells under the R37 placement. Their surface-minus-label differences span 31.563 to 50.423 m. Even the best single shift leaves a maximum absolute discrepancy of 9.430 m. Removing the cell with the largest difference reduces that value to 3.249 m. The discrepancy cannot identify a vertical datum or a flood level.

## What the drawing reveals

The [Layout2 drawing](../R31/Layout2_Survey_Drawing.pdf) identifies **Field Book 148**. Its title block lists a Cassini grid reference and leaves the vertical datum and reference station fields blank. Mean sea level was reported for the survey. The benchmark and the relationship to EGM2008 remain unverified.

![Original survey drawing numbers redrawn from separated vector paths. Amber highlights four new readings.](label_vectors.svg)

The PDF uses line strokes to draw digits. We separated 144 magenta characters into 25 groups in path order and rotated the isolated strokes for visual reading. We manually transcribed the displayed figures and checked them against the [R30 observations](../R30/label_observations.csv). All 21 previous values and text centres matched. The [audit table](label_audit.csv) preserves the printed precision. Labels 06 and 11 overlap near the bridge. Labels 17 and 18 are near the gate. These four readings remain outside the comparison because their physical point identities are unknown. The remaining 21 are also approximate label positions. No reading is treated as a surveyed bed or structure level.

## Results

The road and river traces intersect 29.356 m and 24.706 m from the respective Layout2 starts. Relative station is the signed distance along each **drawing** trace from its intersection. The drawing and R54 map use different lines and the river traces run in opposite directions near the bridge. We use local plan coordinates to sample the same raster, without matching the profiles by row number or common chainage.

| R37 symbol placement | Labels | Distinct cells | Surface minus printed level (m) | Smallest possible worst mismatch (m) |
|---|---:|---:|---:|---:|
| Road | 15 | 5 | 31.563–35.892 | 2.1645 |
| River corridor | 6 | 4 | 33.686–50.423 | 8.3685 |
| Combined | 21 | 7 | 31.563–50.423 | 9.4300 |
| Within 10 m along either drawing axis | 5 | 2 | 33.626–35.892 | 1.1330 |

The near-crossing group is a local diagnostic along two distinct axes. It does not define the opening. The same calculation using the R54 intersection gives 1.200 m for that group. Both placements use two cells there.

For each label, let d be the sampled surface height minus the printed number. For a common adjustment c the largest absolute mismatch is at least half the range of d, since the two extremes are that range apart. Choosing their midpoint attains the bound. This is a descriptive test of a constant shift for the assumed pairings. It provides neither a benchmark correction nor an estimate of survey accuracy. It cannot separate effects of horizontal placement, label displacement, surface cover, survey epoch or reference system.

**Influence of the extreme point.** Label 13 produces the largest difference at the R37 placement. Its 15.358 m figure lies against a surface cell of 65.781 m. The [cell omission check](omit_one_cell.csv) drops one populated cell at a time, including all its labels. Omitting 17-16 removes label 13, leaving 20 values in six cells. The raw differences then span 31.563–38.061 m. Retain the original observation for investigation.

## Method and checks

1. Apply the [R30 drawing scale and axes](../R30/reference_axes.json). Express the projected label centres in metres relative to the drawing intersection, taking page up as grid north.
2. Place the intersection at the R37 map symbol using its vertex in the [R54 local road](../R54/data/local_axes.csv). Independently place it at the R54 map intersection, 2.405 m away. At both locations retain the same scale and orientation. No new surveyed tie was available.
3. Match the coordinates to [local raster footprints](../R54/data/cell_footprints.csv). The 20 previously published R37 samples reproduced exactly at stored precision. All 42 lookups for the two placements matched direct extraction from the original GeoTIFF to 0.001 m. Agreement checks computation only.
4. The two placements assign different cells to labels 00 and 10. Test using unprojected text centres, eight other translations with east and north components in {−5, 0, +5} m, and separate rotations of ±5° about the R37 symbol. These 13 cases include the two primary placements. They are illustrative perturbations, with no assigned probabilities. The sensitivity file reports the number of labels changing cells relative to R37. The median weights labels equally, so a repeated cell can influence it more than once.
5. No vertical correction was applied. The [Copernicus digital surface model](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM) may include trees and buildings. The [R53 paper](../R53/Manuscript_R53.md) remains a numerical study. Its idealised sections have no new site calibration. Do not populate hydraulic sections from this comparison.

## Reproduce

From this directory with the original repository layout, run the public comparison and seven tests using Python 3.10 or later.

```sh
python -B compare.py
python -B -m unittest -v test_compare
```

To inspect the PDF transcription, run `python -B audit_labels.py` with PyMuPDF 1.26.6. Compare the output SVG to the CSV. This extracts the stroke groups and checks a manual reading, without automatic character recognition. Rerun the comparison after any reviewed change.

The optional direct raster check uses GDAL, NumPy and pyproj with the [R37 source files](../R37/README.md). It verifies their hashes and uses the original map transformation. The original context sheet stays private.

```sh
python -B check_tile.py --context /private/context.pdf --dem /private/source.tif
```

produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.
