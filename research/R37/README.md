# R37 — Provisional georeferenced terrain profiles

## What the earlier PDF contains

The user-supplied `MaravalWTP_Dec26_261209_093616(2).pdf` has an embedded geographic viewport. GDAL reads its horizontal CRS as Naparima 1955 / UTM zone 20N (EPSG:2067) and its compound height label as MSL height. The separate Layout2 survey drawing has a scale and Cassini grid label but no embedded geographic transform detected by GDAL. The context PDF's generic MSL label does not establish the Layout2 benchmark or precise vertical datum realization.

## Provisional method

The bridge symbol on the context map supplies one approximate anchor. The Layout2 road and river axes are placed at their intersection using the drawing scale and an assumed grid-north orientation. The context road trace is shown for visual review and is not used to fit the drawing. There is no independent surveyed check. The context bridge symbol is schematic, so the resulting placement is approximate.

The code transforms horizontal coordinates from Naparima 1955 to WGS 84 and samples the Copernicus GLO-30 surface raster in its own horizontal CRS. The recorded operation has a stated 1 m accuracy, which does not include map or anchor error. No vertical conversion is applied. The output is a surface model in EGM2008 heights, not a surveyed road or river bed.

The road output uses five distinct raster cells and the river output four. Sampling every 10 m does not increase the native resolution. The sampled heights differ substantially from the printed Layout2 labels. The cause has not been established. Check the drawing location, control, datum and surface types with the survey team before using these values together. The plots keep vertical scales separate.

## Reproduce privately

Install GDAL Python bindings, NumPy and pyproj. Use the original user-supplied context PDF and the [Copernicus source GeoTIFF](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N10_00_W062_00_DEM/Copernicus_DSM_COG_10_N10_00_W062_00_DEM.tif).

    python context_profile.py --context "MaravalWTP_Dec26_261209_093616(2).pdf" --dem source.tif --out .
    python build_figures.py

The script checks the source hashes. The context PDF SHA-256 is `31a5c00d77185c761ea3c46743c369702ae2626602de7c797f667cb9318132be`. The DEM SHA-256 is `d3767db031118a6eeb62e3af5592a657f852f6ec52e4590a4ddbf6c6a7073820`. The original context PDF is not included in this public repository. The code also reads the R30 reference axes. Install matplotlib for plotting.

## Next survey check

Obtain at least three well-distributed shared control points and independent check points linking Layout2 to the project CRS. Confirm the source coordinate systems and vertical benchmark. Replace the single-anchor assumption with a checked transformation. Obtain a higher-resolution terrain survey and river sections for bridge design. Do not publish private survey control without authorisation.

[Copernicus DEM product description](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM) documents the surface model and vertical reference.

## Attribution

produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

**Preliminary research only. Not for construction or design approval.**
