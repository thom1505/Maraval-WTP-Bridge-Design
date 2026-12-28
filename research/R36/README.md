# R36 — Drawing and satellite terrain profiles

## What was produced

The [profile figure](profile_evidence.svg) shows the R30 printed road and river labels at their approximate projected drawing-axis positions. These are text-centre proxies, not surveyed ground points. The third panel uses actual Copernicus GLO-30 surface elevations sampled along a separate, publicly mapped Maraval River reach. Its distance origin and vertical reference are independent of the drawing. The regional sample is **not** a profile of the proposed bridge or a flood level.

The sample uses the first 240 m of OpenStreetMap way 1339847612, version 2, at 30 m intervals in UTM 20N. Each height is the value of the containing raster cell. Some samples share a cell. The source is a surface model, which may include vegetation and structures. It cannot resolve bridge details or submerged river-bed elevations. Do not infer a design elevation from it.

## Sources and reproducibility

- Drawing labels and axes are in `../R30/`. The original drawing is in `../R31/Layout2_Survey_Drawing.pdf`.
- [Copernicus DEM product description](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM) documents GLO-30 spacing and EGM2008 vertical reference.
- [Source GeoTIFF](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N10_00_W062_00_DEM/Copernicus_DSM_COG_10_N10_00_W062_00_DEM.tif), SHA-256 `d3767db031118a6eeb62e3af5592a657f852f6ec52e4590a4ddbf6c6a7073820`.
- [OpenStreetMap river way](https://www.openstreetmap.org/way/1339847612), [full geometry API](https://www.openstreetmap.org/api/0.6/way/1339847612/full). Downloaded version 2, SHA-256 `576c7cc2b8184883a3a3a72fc14f23341014348b1ffeb624d3b285f9e3dc0d17`. The live API can change. © OpenStreetMap contributors, [ODbL](https://www.openstreetmap.org/copyright).

Install GDAL Python bindings, NumPy and pyproj. Run `python sample_regional_dem.py --dem source.tif --osm way.osm --out regional_dem_samples.csv` with the source files above. Install matplotlib and run `python build_figures.py` to build the figure and PDF.

## Generate a site-specific overlay

1. Obtain surveyed control linking displayed Layout2 PDF point coordinates to known horizontal coordinates. Confirm the exact CRS and transform to EPSG:32620 if necessary. PDF coordinates use the displayed page, top-left origin, as in R30.
2. Copy `control.template.json` to a **private** working file. Enter at least three non-collinear `fit` points and at least one independent `check` point. Each point needs `role`, `x_pt`, `y_pt`, `easting_m` and `northing_m`. Use well-distributed controls and a tolerance selected by the survey team. Set `reviewed` only after review.
3. Obtain a georeferenced DEM covering the axis. Run `python register_profile.py --control private-control.json --dem source.tif --axis road --out private-output`. Repeat with `--axis river` if needed. Review registration residuals, independent checks, control coverage and raster quality.
4. Confirm the survey vertical datum and transform heights to a common reference using an approved transformation before comparing elevations. The script deliberately applies no vertical correction. Its output contains separate DEM samples and projected label proxies at registered chainages.

The affine transformation is a preliminary registration method. A successful numerical check does not verify control quality or survey accuracy. Printed text-centre projections remain approximate. Obtain surveyed road levels and river sections for design. Keep survey control and sensitive coordinates out of public repositories unless authorised.

## Attribution

produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

**Research only. Not for construction or design approval.**
