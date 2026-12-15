# Hydraulic readiness checkpoint — 15 December 2026

**Status: HYDRAULIC INPUT INVENTORY COMPLETE — MANUAL REVIEW REQUIRED.**

The preliminary hydrology checkpoint (commit `882b53b`) is the basis for this stage. Phase 12A inventoried 48 local files, 37 loaded QGIS layers and 18 raster candidates; all 18 raster metadata reads succeeded. No scan or raster-read errors were reported. The 42-row hydraulic sensitivity register was copied with its SHA-256 unchanged: `6373071D61E1EAC75ABCA213C3A9624724FAC61CE3D9EF3EE20D5D8E8644C8C7`.

| Input or result | Readiness |
|---|---|
| Working horizontal CRS | WGS 84 / UTM zone 20N (EPSG:32620) |
| Regional elevation data | Copernicus-derived 30 m projected raster; regional screening only |
| Detailed georeferenced site map | Approximately 0.151 m pixel spacing; image export completed; content and positional accuracy not independently verified |
| Longitudinal profile | Raster-derived, not surveyed channel-bed levels |
| Flow register | 21 native HEC-HMS sampled endpoint peaks and 21 conditional upper-percentile Python mean peaks; 40.402–167.050 m³/s |
| Survey and field requirements | 12 inventory checklist items remain unverified |
| HEC-RAS | Executable not detected in initial scoped inventory; installation not established |
| Hydraulic geometry and native runs | None created or executed |

The two types of flow inputs are distinct metrics and exploratory steady-flow sensitivity cases, not adopted flood discharges. The projected site image does not establish elevation accuracy or bathymetry. The 30 m DEM cannot alone resolve the channel and bridge opening. Horizontal transformation and vertical datum compatibility, ground control, channel cross-sections, structure levels, roughness, boundary conditions, observed flow/flood marks and scour/geotechnical data require review. No bridge dimensions or water levels have been assumed.

## Next stage

Prepare a private field-survey data schema, inspect the site map and verify a HEC-RAS installation. Confirm reach alignment and survey cross-section locations before collecting station-elevation data. Geometry acceptance and boundary-condition review must precede native simulations. No design adoption or independent engineering approval is implied.

Source: Phase 12A inventory summary and Phase 12A.3 console output, 15 December 2026. The private GIS project, detailed site map, local paths and detailed data registers are intentionally excluded from this checkpoint.
