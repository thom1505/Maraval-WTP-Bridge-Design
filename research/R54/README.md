# Maraval R54 | Satellite profiles of the river corridor and access road

[Four-page profile atlas (PDF)](Maraval_R54_Satellite_Profiles.pdf) · [Summary](data/summary.csv) · [All stations](data/stations.csv) · [Map-shift trials](data/registration_trials.csv) · [R53 numerical study](../R53/Manuscript_R53.md)

**What can these profiles resolve?** The 600 m river trace samples 25 distinct GLO-30 cells. A 20 m line across the river at the mapped road intersection traverses just two. Their heights differ by 2.34 m. That step occurs at a raster boundary. It provides no measurement of bank height, bed depth, road grade or freeboard.

![Mapped river, road and five terrain transects on the original surface grid](01_plan.png)

## Surface heights and along-line distances

The reference point is the intersection of the two map traces. Positive river station follows the blue line towards the southwest end of the reach. It does not assign flow direction. Each transect extends 120 m on either side of its river station. Right is positive when facing increasing station. The routes are approximate. Station distances are in projected grid metres. Heights are GLO-30 surface values relative to EGM2008.

| Trace | Station range (m) | Distinct cells sampled | Surface range (m) | Height at zero (m) |
|---|---:|---:|---:|---:|
| River | −300 to +300 | 25 | 46.9–84.6 | 51.2 |
| Access road | −129.3 to +106.4 | 11 | 49.2–60.0 | 51.2 |
| T1 at −180 m | −120 to +120 | 12 | 56.9–105.4 | 57.6 |
| T2 at −90 m | −120 to +120 | 9 | 53.1–101.5 | 60.3 |
| T3 at 0 m | −120 to +120 | 11 | 49.2–105.4 | 51.2 |
| T4 at +90 m | −120 to +120 | 12 | 51.0–85.2 | 62.2 |
| T5 at +180 m | −120 to +120 | 9 | 49.0–60.5 | 49.0 |

![River and road surface profiles with local relief envelopes](02_longitudinal.png)
![T1 to T5 on common vertical limits](03_sections.png)

## Sensitivity at the crossing

The central 20 m of T3 is a resolution test at the scale of the trial opening. It does not locate actual abutments. For the nominal alignment, approximately 13.2 m lies in the cell containing the origin and 6.8 m in the next. The corresponding road lengths are 12.0 and 8.0 m. The road and T3 follow different directions.

We shifted each line by −5, 0 and +5 m in both grid directions, testing nine positions per line. Each segment was clipped against the local cell polygons. Along T3, moving the line 5 m west puts all 20 m in a single cell. Moving it 5 m north brings in a third cell and the range increases to 18.52 m. These offsets are illustrative choices. They neither estimate map error nor represent nine independent observations. The road trial intersects two cells at all nine positions.

![Comparison of grid intersections for a west shift, the mapped line and a north shift](04_resolution.png)

## Method and limitations

1. The original georeferenced project context sheet is held privately. Its checksum and the raster checksum appear in [method.json](data/method.json). The earlier [R37](../R37/context_profile.py) drawing-based profiles were reproduced against the source tile before extending the analysis. R54 uses the longer map traces. Stations differ from R37.
2. Two blue vector strokes on the sheet define the river trace. A straight 14.711 m connector bridges the drawing gap from river station +2.510 to +17.221 m. The **on_join** flag identifies samples on this assumption. The [R37 road trace](../R37/context_trace.json) intersects the river 2.405 m from the earlier symbol anchor. This distance measures a difference between map conventions. Independent survey control is still needed.
3. Transform the EPSG:2067 project grid to WGS84 using the Naparima 1955 to WGS 84 (2) operation. At each transect centre, form a normal to the chord from 30 m before to 30 m after the station. Some lines cross on bends. They are terrain transects and cannot be imported as a set of hydraulic model sections.
4. Sample the containing native cell at one-metre stations and both endpoints. Plot a step midway between unlike adjacent samples. Repeated heights reflect shared pixels. Short cell intersections between samples could be missed. Counts describe sampled cells. The separate 20 m tests use segment clipping without this sampling approximation. The 3 × 3 envelope is the minimum and maximum of the central cell and its eight neighbours. This is local surface relief, with no statistical confidence interpretation.
5. No smoothing, vertical shift, vegetation removal, bed reconstruction or water level calculation was applied. Values are retained to three decimal places for numerical checks only. The original one-arc-second digital surface model can include vegetation and structures. One-metre station spacing does not improve its spatial resolution.

**Design decision.** Keep the layout labels and satellite heights separate. The R30 [river](../R30/river_label_profile.csv) and [road](../R30/road_label_profile.csv) label projections span 15.36–24.03 m together, far below the mapped 51.2 m cell. Their positions and height references have no verified common tie. Do not subtract an inferred constant, adopt a channel slope, or use these heights in the R53 energy calculation. Verify horizontal control and the vertical benchmark, survey the bed, banks, overbanks, road, low chord and approach sections, and collect stage and discharge evidence. The [field plan](../R53/design/field_plan.csv) lists the required observations.

## Reproduction

The public [axes](data/local_axes.csv), [cell polygons](data/cell_footprints.csv), [step intervals](data/cell_runs.csv) and station data use a local origin. To repeat the sensitivity calculation, run the six checks and rebuild the figures from this directory, use the following commands. The first two require only Python 3. The plots used NumPy 2.2.4 and Matplotlib 3.10.1.

```sh
python -B resolution.py
python -B -m unittest -v test_profiles
python -B draw.py
```

Full re-extraction requires the original restricted sheet, the original [Copernicus tile](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N10_00_W062_00_DEM/Copernicus_DSM_COG_10_N10_00_W062_00_DEM.tif), the R37 trace and Python with PyMuPDF, GDAL with PDF support, NumPy and pyproj. Keep the intermediate JSON outside the public repository. Run without Python optimisation. Compare the regenerated folder with the corresponding six files in data before repeating the shift trials.

```sh
python extract_trace.py /private/context.pdf /private/strokes.json
python profiles.py --context /private/context.pdf --dem /private/source.tif --lines /private/strokes.json --out /private/check
```

[Copernicus DEM product information and licence](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM)

produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.
