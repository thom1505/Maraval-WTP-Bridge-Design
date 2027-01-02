# Maraval R59A | Satellite consistency and site-data readiness

## Finding

The R54 surface profiles reproduce the source Copernicus GLO-30 raster. This is a check of the raster extraction and local coordinate calculations. It does not establish independent survey control, channel bathymetry, flood levels, or bridge adequacy.

| Check | Result |
|---|---:|
| Matching 33 × 33 raster windows | 1 |
| Cell footprints checked | 1,089 |
| Largest local corner discrepancy | 0.0007054 m |
| Station records checked | 2,044 |
| Station cell mismatches | 0 |
| Largest station height difference from the source | 0.0004946 m |
| Published shift trials reproduced | 18 |

The submillimetre differences reflect rounding of published values and coordinates. They do not describe survey or satellite accuracy. The source tile SHA-256 is recorded in [validation.json](validation.json).

## What the satellite data can resolve

The nominal 20 m line across the crossing in R54 intersects two GLO-30 cells. Their surface values differ by 2.340 m. With the illustrative ±5 m shifts in each grid direction, the line intersects one to three cells and the sampled surface range is 0 to 18.519 m. These are changes in sampled surface values, not estimates of vertical error or confidence intervals. The 20 m line is a scale test and does not identify surveyed abutments.

The surface model can include vegetation and structures. Its elevations cannot establish the riverbed, low chord, deck elevation or a 1 m freeboard margin. The R54 traces use mapped lines and a short assumed connector. An independent survey tie and vertical datum reconciliation remain outstanding. The R58C/R58F sections are schematic and their bed elevations are relative. Do not register them to the satellite by fitting an arbitrary height offset.

## Next model stage

1. Confirm the horizontal coordinate reference system and vertical benchmark with the surveyor. Obtain the survey control report and document any transformation to EGM2008 before comparing heights.
2. Survey the bed, banks, floodplain and road, plus bridge low chord, deck, opening and any obstructions. Include sections upstream and downstream of the proposed crossing and at hydraulic controls. Confirm flow direction and section orientation in the field.
3. Obtain design discharge estimates with their source and uncertainty. Establish a defensible downstream stage or normal-depth energy slope with supporting evidence. Record observed flood levels and discharge measurements where available.
4. Populate a private copy of [survey_inputs.template.json](survey_inputs.template.json). The preflight checks basic completeness and consistency only. It cannot establish the quality of the observations or approve a design.
5. Build surveyed HEC-RAS sections and a bridge representation. Run the selected flow and boundary scenarios, inspect warnings, compare measured stages where available, and review freeboard and scour separately.

## Reproduce

From the repository root, with Python 3, GDAL Python bindings, NumPy and pyproj installed, download the [source tile](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N10_00_W062_00_DEM/Copernicus_DSM_COG_10_N10_00_W062_00_DEM.tif) to a local path. The script checks its SHA-256. Use a local path outside the repository for the raster and private survey data.

```sh
python research/R59A/validate_satellite.py --dem /path/to/source.tif --out /path/to/validation.json
python -m unittest discover -s research/R59A -p "test_*.py"
python research/R59A/check_survey_inputs.py /private/survey_inputs.json
```

The blank template intentionally returns an incomplete status and a nonzero exit code. A successful preflight returns ready for engineering review and never design approval.

## Sources

- [R54 methods and trace limitations](../R54/README.md)
- [R58F synthetic project and execution instructions](../R58F/README.md)
- [Copernicus DEM product description](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM)
- [Copernicus DEM source DOI](https://doi.org/10.5270/ESA-c5d3d65)
- [AWS open-data registry](https://registry.opendata.aws/copernicus-dem/)

Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.
