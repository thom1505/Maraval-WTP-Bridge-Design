# Maraval WTP Bridge Design — Preliminary GIS and Catchment Assessment

**Date:** 9 December 2026  
**Revision:** 01 — Preliminary assessment  
**Status:** NOT FOR CONSTRUCTION

## 1. Purpose and scope

This assessment establishes a preliminary geospatial and hydrological basis for subsequent bridge hydraulic and structural design. Work completed comprises terrain preparation, drainage analysis, preliminary catchment delineation, catchment morphometry, longest modelled drainage-path analysis and engineering mapping.

This public report summarizes the methodology and aggregate findings. Raw surveys, proprietary drawings, exact crossing and outlet coordinates, editable GIS datasets and source code are excluded.

## 2. Data and methodology

| Component | Method or source |
| --- | --- |
| Regional terrain | Copernicus GLO-30 digital surface model (DSM) |
| Working grid | 30 m × 30 m; 900 m² per cell |
| Horizontal CRS | WGS 84 / UTM zone 20N (EPSG:32620) |
| GIS environment | QGIS 3.44.16 |
| Terrain derivatives | Projected elevation, hillshade, slope in degrees and percent, aspect |
| Drainage routing | GRASS r.watershed, single-flow-direction (D8) |
| Preliminary basin delineation | GRASS r.water.outlet using a selected modelled outlet |
| Initial watershed threshold | 500 grid cells (0.45 km² nominal area) |
| Geographic context | Named OpenStreetMap road ways and populated-place/locality points |
| Crossing identification | Digitized from supplied site mapping; survey verification outstanding |

The regional surface model was projected onto a metric grid before generating terrain derivatives and drainage rasters. The preliminary basin was extracted from the D8 drainage direction grid. Catchment metrics were computed from the raster mask. The longest connected modelled drainage path was traced and exported as a longitudinal elevation profile.

Named roads and localities were added to the engineering maps to improve geographic interpretation. These features provide context, not a surveyed road inventory.

## 3. Preliminary computational results

| Parameter | Result |
| --- | ---: |
| Catchment cells | 14,564 |
| Contributing catchment area | 13.1076 km² |
| Equivalent area | 1,310.76 ha |
| Raster-derived perimeter | 20.82 km |
| Minimum surface elevation | 52.24 m |
| Maximum surface elevation | 653.63 m |
| Mean surface elevation | 256.36 m |
| Catchment relief | 601.40 m |
| Mean terrain slope | 39.54% |
| Median terrain slope | 38.73% |
| Maximum terrain slope | 164.85% |
| Longest modelled drainage path | 7.328 km |
| Longitudinal profile cell count | 208 |
| Elevation drop along longest path | 590.41 m |
| Longest path endpoint gradient | 8.06% |
| Connected catchment cells | 14,564 |
| Terminal cells within traced basin | 1 |
| Computational drainage connectivity | 100% |
| Outlet accumulation | 14,564 cells |
| Negative accumulation cells within catchment | 0 |
| DEM, slope and accumulation coverage within catchment | 100% |

Area calculation: 14,564 × 900 m² = 13,107,600 m² = 13.1076 km². The perimeter is grid-dependent, not surveyed. The endpoint gradient is total elevation drop divided by path length; it is distinct from mean terrain slope and is not a surveyed channel-bed slope.

## 4. Computational quality assurance

The reported regional flow accumulation, direction, watershed basins and stream-segment rasters passed readability checks and matched the projected terrain grid and CRS. The direction raster contained no unexpected direction codes. Approximately 0.1227% of valid regional accumulation cells were negative, indicating potentially underestimated contributing areas under GRASS conventions; none occurred within the selected preliminary catchment.

Within the basin, outlet accumulation matched the catchment cell count, all cells connected to one terminal cell, terrain and associated raster coverage was complete, and the delineated basin did not touch the regional raster boundary.

These checks support internal computational consistency only. They do not independently validate the actual watershed boundary, crossing location, river alignment, elevations or hydraulic behaviour.

## 5. Engineering mapping outputs

### Map 02 — Preliminary catchment delineation

The map presents the modelled contributing basin, terrain hillshade, drainage network, crossing marker and preliminary catchment characteristics.

![Preliminary catchment map](Catchment_Map/02_Maraval_Catchment_With_Bridge.png)

[PDF version](Catchment_Map/02_Maraval_Catchment_With_Bridge.pdf)

### Map 03 — Integrated catchment and access roads

The integrated map adds named roads and localities, a regional catchment view, a bridge-vicinity inset, scale bars, north direction, map key and catchment statistics. Road and locality layers provide geographic context without replacing survey information.

![Integrated catchment map](Integrated_Map/03_Maraval_Integrated_Catchment_Map.png)

[PDF version](Integrated_Map/03_Maraval_Integrated_Catchment_Map.pdf)

The four linked map exports were published in Git commit `7caba641e7e60cfce760135903a921cd1113b6aa`.

## 6. Preliminary engineering interpretation

The delineated catchment exhibits substantial relief and steep terrain. These characteristics suggest potential for rapid runoff response under intense rainfall and warrant assessment of design flood discharge, flow velocities, sediment movement, debris loading and scour. Neither steep terrain nor computed drainage connectivity alone establishes flood magnitude, frequency, channel capacity or bridge opening.

The modelled longest drainage path provides a preliminary input for time-of-concentration assessment. Selection and calibration of an appropriate hydrological method require verification of contributing area, flow path, channel characteristics, land cover, soils and design rainfall.

## 7. Limitations

- The 30 m Copernicus DSM represents surface elevations and may include vegetation and built features. It is not a detailed bare-earth or channel-bed survey.
- The preliminary outlet and digitized crossing marker require survey confirmation and sensitivity testing. Internal agreement between D8 accumulation and basin cell counts does not demonstrate that the correct physical outlet was selected.
- The D8 drainage network is modelled, not surveyed. Its geometry and elevation gradients cannot substitute for channel cross-sections.
- OpenStreetMap coverage and positional accuracy vary; unnamed and unmapped roads are not represented by the named-road extraction.
- Vertical datum compatibility, local topographic and bathymetric information, hydrometeorological inputs and geotechnical conditions remain to be established.
- No design discharge, flood level, bridge span, freeboard, scour depth, foundation capacity or structural adequacy has been established.

## 8. Recommended next phases

1. **Outlet and catchment verification:** compare plausible outlet selections, check catchment stability and validate against site survey and available drainage mapping.
2. **Hydrological characterization:** obtain rainfall/IDF data, soils and land-cover information; assess losses, time of concentration and runoff parameters.
3. **Design flood estimation:** select applicable design criteria and return periods, develop and validate design hydrographs using an appropriate rainfall-runoff method such as HEC-HMS.
4. **Hydraulic assessment:** obtain surveyed channel geometry and appropriate boundary conditions; evaluate water levels, velocities, backwater, freeboard and crossing alternatives using HEC-RAS or an equivalent method.
5. **Scour and geotechnical assessment:** establish erosion mechanisms and foundation conditions from hydraulic outputs and site investigations.
6. **Structural design:** undertake applicable load combinations, structural analysis, foundation design, drawings, specifications and independent engineering review.

## 9. Conclusion

The preliminary GIS phase has produced a coherent set of terrain, drainage, catchment and geographic mapping outputs. The reported contributing area of 13.1076 km² and longest modelled flow path of 7.328 km form a preliminary basis for further hydrological investigation. Physical verification and design criteria must be established before the results are used for final bridge design.

## Sources and attribution

- Project QGIS screenshots, exported map previews and computational console reports supplied on 9 December 2026. Underlying local datasets and scripts have not been independently rerun for this report.
- Copernicus DEM GLO-30 surface model.
- GRASS GIS r.watershed and r.water.outlet computational workflow.
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) — road and locality data, ODbL.

**PRELIMINARY — NOT FOR CONSTRUCTION. Survey verification and engineering review outstanding.**
