# Maraval Water Treatment Plant — Bridge Engineering Design

### Integrated Geospatial, Hydrological, Hydraulic and Structural Engineering Assessment

![QGIS](https://img.shields.io/badge/QGIS-3.44-green)
![GRASS GIS](https://img.shields.io/badge/GRASS_GIS-8.5-green)
![GDAL](https://img.shields.io/badge/GDAL-3.13-blue)
![Status](https://img.shields.io/badge/Status-Preliminary-orange)

**Engineering project:** Rheal Thomas  
**Study area:** Maraval, Trinidad and Tobago  
**Last updated:** 9 December 2026  
**Current stage:** Preliminary GIS and hydrological assessment

> **PRELIMINARY — NOT FOR CONSTRUCTION.** Internal computational checks have been completed for the selected catchment; physical verification and engineering design remain outstanding.


<!-- HYDROLOGY_CHECKPOINT_START -->

## Latest Hydrological Research

| Research Indicator | Result |
|---|---:|
| Catchment area | 13.1076 km2 |
| Outlet candidates tested | 29 |
| Maximum outlet sensitivity | 1.188% |
| Tree cover | 78.085% |
| Built-up area | 13.125% |
| Soil groups D and D/D | 97.062% |
| Reference Curve Number | 81.007 |
| Rainfall-runoff experiments | 24 |
| Time of concentration | 48.67-68.13 minutes |
| Reference basin lag | 37.39 minutes |

### Figure 04 - Outlet Sensitivity

![Outlet sensitivity](03_GIS_Mapping/Hydrological_Atlas/04_Maraval_Outlet_Sensitivity.png)

### Figure 05 - Land Cover

![Land cover](03_GIS_Mapping/Hydrological_Atlas/05_Maraval_Land_Cover.png)

### Figure 06 - Hydrological Soil Groups

![Hydrological soils](03_GIS_Mapping/Hydrological_Atlas/06_Maraval_Hydrological_Soils.png)

### Figure 07 - Spatial Curve Number

![Curve Number](03_GIS_Mapping/Hydrological_Atlas/07_Maraval_Reference_Curve_Number.png)

### Figure 08 - Rainfall-Runoff Sensitivity

![Runoff sensitivity](03_GIS_Mapping/Hydrological_Atlas/08_Maraval_Rainfall_Runoff_Sensitivity.png)

### Figure 09 - Catchment Response Time

![Response time](03_GIS_Mapping/Hydrological_Atlas/09_Maraval_Response_Time_Comparison.png)

## Technical Documentation

[Complete Hydrological Research Report](03_GIS_Mapping/Hydrological_Atlas/README.md)

Results remain preliminary. Physical validation,
design rainfall and hydraulic assessment are outstanding.

<!-- HYDROLOGY_CHECKPOINT_END -->

## Project overview

This project develops an integrated engineering assessment for a proposed bridge crossing over the Maraval River providing access towards the Maraval Water Treatment Plant. The work establishes a structured progression from terrain and drainage analysis through hydrological modelling, hydraulic assessment, scour evaluation, foundation and structural design.

The objective is to support an evidence-based design that considers flood conveyance, hydraulic performance, structural safety, durability and access requirements. Design flood discharge, bridge opening, deck elevation and foundation conditions have not yet been established.

## Project at a glance

| Engineering indicator | Preliminary result |
|---|---:|
| Contributing catchment area | **13.1076 km²** |
| Catchment area | 1,310.76 ha |
| Terrain grid resolution | 30 m |
| Catchment cells | 14,564 |
| Raster-derived perimeter | 20.82 km |
| Minimum surface elevation | 52.24 m |
| Maximum surface elevation | 653.63 m |
| Mean surface elevation | 256.36 m |
| Catchment relief | 601.40 m |
| Mean terrain slope | 39.54% |
| Median terrain slope | 38.73% |
| Maximum terrain slope | 164.85% |
| Longest modelled drainage path | **7.328 km** |
| Longitudinal profile cells | 208 |
| Elevation drop along longest path | 590.41 m |
| Flow-path endpoint gradient | 8.06% |
| Computational drainage connectivity | **100%** |
| Negative accumulation cells within basin | 0 |
| Engineering map sheets | 3 |
| Internal computational verification | Completed for selected basin |
| Physical outlet and survey verification | Outstanding |
| Design flood and structural design | Not yet established |

## Engineering map gallery

### Figure 01 — Project location and regional terrain context

The initial map establishes the project setting and provides regional terrain and modelled drainage context.

![Maraval bridge location map](03_GIS_Mapping/Location_Map/01_Maraval_Bridge_Location_Map.png)

[View PDF](03_GIS_Mapping/Location_Map/01_Maraval_Bridge_Location_Map.pdf)

### Figure 02 — Preliminary catchment delineation

The preliminary contributing area was derived using the D8 drainage-direction grid. The map presents the modelled upstream catchment, drainage network, terrain and crossing marker. The crossing and hydrological outlet require independent verification.

![Preliminary catchment delineation](03_GIS_Mapping/Catchment_Map/02_Maraval_Catchment_With_Bridge.png)

[View PDF](03_GIS_Mapping/Catchment_Map/02_Maraval_Catchment_With_Bridge.pdf)

### Figure 03 — Integrated terrain, drainage, roads and localities

The integrated map combines regional terrain, the preliminary catchment, modelled drainage, named roads and localities, a bridge-vicinity inset and catchment statistics. Geographic context is derived from OpenStreetMap; road geometry is not a substitute for site survey.

![Integrated catchment and access roads](03_GIS_Mapping/Integrated_Map/03_Maraval_Integrated_Catchment_Map.png)

[View PDF](03_GIS_Mapping/Integrated_Map/03_Maraval_Integrated_Catchment_Map.pdf)

## Main engineering capabilities

### Completed preliminary work

- Regional surface-elevation data acquisition and projection onto a metric grid.
- Terrain elevation, slope, aspect and hillshade processing.
- Single-flow-direction (D8) drainage modelling and flow accumulation.
- Preliminary outlet-based catchment delineation.
- Catchment area, relief, slope and perimeter assessment.
- Longest connected drainage-path tracing and longitudinal profile generation.
- Geographic context mapping using named OpenStreetMap roads and localities.
- Automated engineering map generation and internal raster consistency checks.

### Planned engineering applications

- Design rainfall and rainfall-runoff modelling to estimate design hydrographs.
- Existing and proposed crossing hydraulic modelling, including water levels, velocities and afflux.
- Evaluation of bridge opening, deck elevation and freeboard against approved design criteria.
- Scour, erosion and geotechnical assessment.
- Structural and foundation design, drawings, specifications and cost estimates.

## Engineering methodology

The workflow separates preliminary computational analysis from physical validation and subsequent design decisions.

```mermaid
flowchart TD
    A[Copernicus GLO-30 surface model] --> B[Metric terrain grid and derivatives]
    B --> C[D8 flow direction and accumulation]
    C --> D[Preliminary catchment delineation]
    D --> E[Catchment metrics and longest flow path]
    E --> F[GIS mapping and computational checks]
    F --> G[Outlet sensitivity and survey verification]
    G --> H[Rainfall soils and land cover]
    H --> I[Design hydrographs and hydrology]
    I --> J[Hydraulic model and crossing alternatives]
    J --> K[Scour and geotechnical assessment]
    K --> L[Structural design and independent review]
```

Stages through GIS mapping and internal checks are completed on a preliminary basis. Subsequent stages are planned, not completed.

## Computational testing and verification

| Verification check | Reported outcome |
|---|---|
| Regional flow accumulation, direction, basins and stream raster readability | Passed |
| Raster grids and CRS compared with projected DEM | Matched |
| Unexpected regional drainage-direction codes | 0 |
| Catchment cells connected to a terminal cell | 14,564 of 14,564 |
| Terminal cells within traced basin | 1 |
| Outlet accumulation compared with catchment cell count | Matched |
| Negative accumulation cells in selected catchment | 0 |
| DEM, slope and accumulation coverage within basin | 100% each |
| Selected catchment touches regional raster boundary | No |

These are the reported internal checks from the project console output. They establish computational consistency for the selected basin, not independent accuracy of the selected outlet, river alignment, elevations or flood response. Regional flow accumulation included negative values outside the selected catchment; their absence within the basin is not proof of physical completeness.

## Principal engineering findings

The preliminary contributing area is calculated from 14,564 cells, each representing 900 m². The substantial relief and steep terrain suggest potential for rapid runoff response under intense rainfall. Design investigations should therefore consider flow conveyance, flood levels, velocities, sediment movement, debris and scour.

The longest modelled drainage path provides a preliminary input to time-of-concentration studies. Its endpoint gradient is not a surveyed channel-bed slope, and the mean terrain slope is a separate spatial statistic. These results alone do not establish a flood discharge or final bridge dimensions.

## Technical documentation

- [Preliminary GIS and Catchment Assessment — complete technical report](03_GIS_Mapping/Preliminary_GIS_Results.md)
- [Map 01 — published location and terrain outputs](03_GIS_Mapping/Location_Map/)
- [Map 02 — published catchment outputs](03_GIS_Mapping/Catchment_Map/)
- [Map 03 — published integrated mapping outputs](03_GIS_Mapping/Integrated_Map/)

## Engineering software and data environment

| Tool or dataset | Role | Status |
|---|---|---|
| QGIS 3.44.16 | Spatial analysis and cartography | Used |
| GRASS GIS 8.5 | Terrain drainage and catchment modelling | Used |
| GDAL 3.13.3 | Raster processing | Used |
| Python / PyQGIS | Computational analysis and map generation | Used locally |
| Copernicus GLO-30 DSM | Regional surface elevation | Used |
| OpenStreetMap | Named road and locality context | Used |
| HEC-HMS | Rainfall-runoff modelling | Planned |
| HEC-RAS | River and bridge hydraulics | Planned |
| Structural analysis and CAD software | Detailed design and documentation | To be selected or confirmed |

**Horizontal coordinate reference system:** WGS 84 / UTM zone 20N (EPSG:32620). Vertical datum compatibility requires verification.

## Development roadmap

- [x] Project initiation and preliminary GIS data collection
- [x] Regional terrain projection and derivative generation
- [x] D8 drainage network and flow accumulation
- [x] Preliminary catchment delineation
- [x] Catchment morphometry and computational checks
- [x] Longest drainage path and longitudinal profile
- [x] Location, catchment and integrated engineering maps
- [x] Preliminary technical results documentation
- [ ] Outlet sensitivity and physical catchment verification
- [ ] Detailed site, channel and crossing surveys
- [ ] Soil and land-cover characterization
- [ ] Rainfall frequency and intensity-duration-frequency assessment
- [ ] Design criteria and return-period selection
- [ ] Time of concentration and design hydrographs
- [ ] HEC-HMS or equivalent rainfall-runoff assessment
- [ ] HEC-RAS or equivalent hydraulic assessment
- [ ] Bridge opening, afflux and freeboard evaluation
- [ ] Scour and geotechnical assessment
- [ ] Structural and foundation design
- [ ] Drawings, specifications, quantities and cost estimates
- [ ] Independent engineering review and approval

## Project significance

The integrated workflow connects regional watershed behaviour with the later hydraulic and structural design stages. It is intended to improve the traceability of engineering assumptions and help ensure that crossing alternatives are assessed against appropriate hydrological, hydraulic and geotechnical evidence before structural design decisions are finalized.

## Data governance and scientific integrity

This public repository documents selected engineering outputs. Private survey information, proprietary drawings, detailed coordinates, editable GIS datasets, confidential calculations and new computational scripts are not part of this README update. Public mapping should be reviewed against applicable disclosure permissions. Previously published material is not altered by this update.

The 30 m Copernicus DSM is not a detailed bare-earth or river-bed survey. Modelled drainage paths, catchment boundaries and OpenStreetMap features require appropriate physical verification. No validated design flood, hydraulic performance, scour depth, foundation capacity or structural adequacy is claimed.

**Sources:** project computational outputs and mapping records dated 9 December 2026; Copernicus GLO-30; GRASS GIS drainage analysis; © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). The underlying private data and scripts have not been independently rerun for this public summary.

---

**Author:** Rheal Thomas  
**Status:** Preliminary engineering assessment — not approved for construction.
