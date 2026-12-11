# Maraval Water Treatment Plant — Bridge Engineering Design

### Integrated geospatial, hydrological, hydraulic and structural engineering assessment

**Engineering investigation:** Rheal Thomas  
**Study area:** Maraval, Trinidad and Tobago  
**Research checkpoint:** 11 December 2026  
**Status:** Preliminary Engineering Assessment — Design Verification Pending

## 1. Executive summary and project purpose

The investigation supports preliminary engineering of a proposed crossing over the Maraval River providing access towards the Maraval Water Treatment Plant. The objective is to develop an evidence-based basis for flood conveyance, crossing hydraulics, foundation and structural design, durability and access requirements. The project has progressed from watershed characterization to historical rainfall-runoff modelling and cross-model computational verification.

The retained catchment is 13.1076 km². Five complete IMERG rainfall years (2020–2024) yielded 263,088 source records, 87,696 catchment-weighted half-hour intervals and 35 annual maxima. Nine Python simulations and three HEC-HMS 4.14 simulations have been computed. For the 27 June 2023 six-hour rainfall window (84.660 mm), HEC-HMS instantaneous peaks range from 63.851 to 89.793 m³/s. Matched-interval peak discrepancies relative to Python are 1.90–2.63%, with runoff-volume discrepancies about 0.015% or less. The results are historical sensitivity estimates, not adopted design floods.

## 2. GIS and catchment characterization

| Indicator | Result |
|---|---:|
| Catchment area | 13.1076 km² (1,310.76 ha) |
| DEM grid / catchment cells | 30 m / 14,564 |
| Raster-derived perimeter | 20.82 km |
| Surface elevation range | 52.24–653.63 m |
| Relief | 601.40 m |
| Mean / median slope | 39.54 / 38.73% |
| Longest drainage path | 7.328 km |
| Flow path drop / endpoint gradient | 590.41 m / 8.057% |
| Outlet candidates / screened candidates | 29 / 5 |
| Screened catchment area range | 12.9519–13.1328 km² |
| Maximum absolute area variation | 1.188% |
| Tree cover / built-up / grassland | 78.085 / 13.125 / 8.743% |
| Shrubland / bare or sparse vegetation | 0.036 / 0.011% |
| Hydrological soil groups C / D / D-D | 2.938 / 84.215 / 12.848% |
| Combined D and D/D | 97.062% |
| Empirical time of concentration range | 48.67–68.13 min |
| Empirical lag range | 29.20–40.88 min |

The terrain workflow uses Copernicus GLO-30, GRASS D8 drainage and QGIS in WGS 84 / UTM zone 20N (EPSG:32620). All 14,564 retained basin cells connect to one terminal cell; the reconstructed catchment agrees exactly with the baseline accumulation. DEM, slope and accumulation coverage are complete. No negative accumulation cells occur in the retained basin. Outlet sensitivity supports retaining the existing computational outlet pending field confirmation. Land-cover and soil assignment coverage and area reconciliation passed; 131,076 analysis-grid cells were assigned CN values.

## 3. Rainfall losses and catchment response

ESA WorldCover 2021 and HYSOGs250m provide exploratory composite CN estimates. The 24 hypothetical runoff comparisons and empirical Kirpich/NRCS response-time estimates inform the following coupled scenarios. At 150 mm hypothetical rainfall the reference direct runoff estimate was 96.723 mm (1,267,801 m³).

| Parameter | Lower | Reference | Upper |
|---|---:|---:|---:|
| Composite Curve Number | 78.127 | 81.007 | 85.378 |
| Initial abstraction (mm) | 14.222 | 11.910 | 8.700 |
| Basin lag (min) | 40.879 | 37.387 | 32.289 |

## 4. Historical rainfall and Python simulations

NASA GPM IMERG V07 half-hourly rainfall was weighted over three cells (77.1285%, 18.9302%, 3.9412%). Annual totals for 2020–2024 are 1,368.104, 2,013.099, 2,209.926, 1,501.271 and 1,481.996 mm respectively. The Python implementation uses cumulative SCS CN losses (initial abstraction = 0.2 times potential maximum retention) and a mass-normalized triangular unit hydrograph. All nine historical runs passed numerical mass-balance checks. Peak values below are five-minute interval averages in m³/s.

| Duration | Event start (UTC) | Rainfall (mm) | Lower peak | Reference peak | Upper peak |
|---|---|---:|---:|---:|---:|
| 60 min | 2022-10-05 14:30 | 41.216 | 23.814 | 32.647 | 50.655 |
| 360 min | 2023-06-27 15:00 | 84.660 | 65.524 | 75.409 | 91.267 |
| 1440 min | 2022-10-05 12:30 | 121.913 | 51.312 | 62.955 | 83.464 |

## 5. HEC-HMS historical sensitivity assessment

Three basin parameter cases were evaluated using identical 84.660425 mm rainfall, five-minute steps, SCS CN loss, standard SCS unit hydrograph (PRF 484), zero separate impervious percentage and no baseflow. The simulation covers 15:00–23:30 UTC, including the six-hour rainfall window and a 150-minute recession window. All three runs produced 103 valid instantaneous discharge samples.

| Metric | Lower | Reference | Upper |
|---|---:|---:|---:|
| Instantaneous HEC-HMS peak (m³/s) | 63.851070 | 73.770797 | 89.793440 |
| Instantaneous peak time (UTC) | 18:25 | 18:20 | 18:15 |
| Integrated HEC-HMS runoff (m³) | 459,371.35 | 524,317.23 | 633,094.79 |
| Effective rainfall (mm) | 35.051700 | 40.003639 | 48.300186 |
| Rainfall losses (mm) | 49.608725 | 44.656787 | 36.360239 |
| Runoff coefficient (%) | 41.396 | 47.249 | 57.051 |
| Final discharge (m³/s) | 0.060496 | 0.037230 | 0.010836 |

![HEC-HMS sensitivity hydrographs](04_Hydrological_Analysis/Historical_Storm_Figures/19_Maraval_HECHMS_Sensitivity_Hydrographs.png)

## 6. Cross-model computational verification

Adjacent HEC-HMS endpoint values were averaged to estimate five-minute means for comparison with Python across 102 common intervals. Differences are HEC-HMS minus Python, divided by Python for percentages.

| Matched-interval metric | Lower | Reference | Upper |
|---|---:|---:|---:|
| Common intervals | 102 | 102 | 102 |
| Python peak mean (m³/s) | 65.523534 | 75.408523 | 91.266680 |
| HEC-HMS estimated peak mean (m³/s) | 63.803082 | 73.630917 | 89.531844 |
| Peak difference (%) | -2.625701 | -2.357302 | -1.900842 |
| Peak interval end (UTC), both models | 18:30 | 18:25 | 18:15 |
| RMSE (m³/s) | 0.967179 | 1.037935 | 1.179072 |
| MAE (m³/s) | 0.660042 | 0.705040 | 0.761935 |
| Maximum absolute residual (m³/s) | 2.141382 | 2.290564 | 3.611450 |
| Mean signed residual (m³/s) | -0.002247 | -0.001276 | -0.000229 |
| Python integrated volume (m³) | 459,440.10 | 524,356.27 | 633,101.79 |
| Relative volume difference (%) | -0.014965 | -0.007446 | -0.001107 |

![Cross-model peak comparison](04_Hydrological_Analysis/Historical_Storm_Figures/20_Maraval_Cross_Model_Peaks.png)

The upper case yields about 40.6% higher instantaneous peak and 37.8% higher integrated volume than the lower case, with a peak ten minutes earlier. These findings show combined sensitivity to CN, abstraction and lag, not their separately isolated effects.

## 7. Engineering workflow

```mermaid
flowchart TD
 A[Terrain and D8 drainage] --> B[Catchment and outlet checks]
 B --> C[Land cover, soils, CN and lag]
 C --> D[Five-year rainfall assessment]
 D --> E[Nine Python simulations]
 E --> F[Three six-hour HEC-HMS runs and verification]
 F --> G[Remaining historical runs and field verification]
 G --> H[Frequency analysis and design discharge]
 H --> I[HEC-RAS bridge hydraulics]
 I --> J[Scour and geotechnical assessment]
 J --> K[Structural design and independent review]
 classDef done fill:#e7f3e8,stroke:#428653,color:#153b20
 class A,B,C,D,E,F done
```

## 8. Engineering atlas and technical documentation

The atlas comprises 23 numbered figures. Figures 01–09 cover spatial and hydrological characterization; Figures 10–23 cover rainfall and flood modelling. The earlier figures remain available as historical checkpoints.

### Figure 01 — Project location and regional terrain

![Project location and regional terrain](03_GIS_Mapping/Location_Map/01_Maraval_Bridge_Location_Map.png)

[PDF export](03_GIS_Mapping/Location_Map/01_Maraval_Bridge_Location_Map.pdf)

### Figure 02 — Preliminary catchment delineation

![Preliminary catchment delineation](03_GIS_Mapping/Catchment_Map/02_Maraval_Catchment_With_Bridge.png)

[PDF export](03_GIS_Mapping/Catchment_Map/02_Maraval_Catchment_With_Bridge.pdf)

### Figure 03 — Integrated terrain, drainage and access

![Integrated terrain, drainage and access](03_GIS_Mapping/Integrated_Map/03_Maraval_Integrated_Catchment_Map.png)

[PDF export](03_GIS_Mapping/Integrated_Map/03_Maraval_Integrated_Catchment_Map.pdf)

### Figure 04 — Outlet sensitivity

![Outlet sensitivity](03_GIS_Mapping/Hydrological_Atlas/04_Maraval_Outlet_Sensitivity.png)

[PDF export](03_GIS_Mapping/Hydrological_Atlas/04_Maraval_Outlet_Sensitivity.pdf)

### Figure 05 — Land cover

![Land cover](03_GIS_Mapping/Hydrological_Atlas/05_Maraval_Land_Cover.png)

[PDF export](03_GIS_Mapping/Hydrological_Atlas/05_Maraval_Land_Cover.pdf)

### Figure 06 — Hydrological soil groups

![Hydrological soil groups](03_GIS_Mapping/Hydrological_Atlas/06_Maraval_Hydrological_Soils.png)

[PDF export](03_GIS_Mapping/Hydrological_Atlas/06_Maraval_Hydrological_Soils.pdf)

### Figure 07 — Spatial reference Curve Number

![Spatial reference Curve Number](03_GIS_Mapping/Hydrological_Atlas/07_Maraval_Reference_Curve_Number.png)

[PDF export](03_GIS_Mapping/Hydrological_Atlas/07_Maraval_Reference_Curve_Number.pdf)

### Figure 08 — Rainfall-runoff sensitivity

![Rainfall-runoff sensitivity](03_GIS_Mapping/Hydrological_Atlas/08_Maraval_Rainfall_Runoff_Sensitivity.png)

[PDF export](03_GIS_Mapping/Hydrological_Atlas/08_Maraval_Rainfall_Runoff_Sensitivity.pdf)

### Figure 09 — Catchment response time

![Catchment response time](03_GIS_Mapping/Hydrological_Atlas/09_Maraval_Response_Time_Comparison.png)

[PDF export](03_GIS_Mapping/Hydrological_Atlas/09_Maraval_Response_Time_Comparison.pdf)

### Historical hydrology — Figures 10–23

[View all 14 rainfall and flood modelling figures](04_Hydrological_Analysis/Historical_Storm_Figures/README.md)

| Technical report | Scope |
|---|---|
| [Preliminary GIS and Catchment Assessment](03_GIS_Mapping/Preliminary_GIS_Results.md) | Terrain, D8 drainage, catchment, morphometry and maps 01–03 |
| [Preliminary Hydrological Assessment](03_GIS_Mapping/Hydrological_Atlas/README.md) | Outlet screening, land cover, soil and CN lookup assumptions, hypothetical runoff and response-time calculations |
| [Historical Rainfall and HEC-HMS Assessment](04_Hydrological_Analysis/Historical_Rainfall_HEC_HMS_Assessment.md) | Rainfall processing, Python runs, HEC-HMS configuration, DSS verification, three-scenario results and residual analysis |

## 9. Development roadmap

| Workstream | Status |
|---|---|
| GIS, drainage, outlet sensitivity, land cover, soils and CN | Preliminary computational work complete |
| Historical rainfall 2020–2024 | Five years processed; gauge comparison pending |
| Python historical modelling | 9 of 9 planned simulations computed |
| HEC-HMS historical modelling | 3 of 9 planned simulations computed; 1 h and 24 h cases pending |
| Matched hydrograph verification | All three six-hour scenarios checked |
| Long-term rainfall / frequency analysis | Pending; 2001–2019 not yet processed |
| Survey, measured flow calibration, design criteria and adopted discharge | Pending |
| HEC-RAS, opening, afflux, freeboard, scour and geotechnical analysis | Pending |
| Structural design, drawings, quantities and independent review | Pending |

## 10. Software, evidence and limitations

QGIS 3.44.16, GRASS GIS 8.5, GDAL 3.13.3, Python/PyQGIS, HEC-HMS 4.14, HEC-DSS and PowerShell/Jython support the completed computational work. HEC-RAS and structural software are planned for subsequent stages.

The 30 m surface model is not a surveyed channel or bare-earth model. Vertical datum, outlet location and channel geometry require field verification. WorldCover 2021 may not reflect recent development; built-up land is not directly connected impervious area. Resampling the approximately 250 m soil product to a 10 m grid adds no new soil information. The satellite rainfall series requires ground-gauge assessment; five years of annual maxima are not sufficient to establish a defensible design-frequency analysis alone. Historical windows can overlap and are not necessarily complete storms. Each event starts with fresh initial abstraction; antecedent moisture adjustment, baseflow and explicit channel routing are excluded. Lower, reference and upper cases are coupled parameter scenarios, not statistical confidence bounds. Shared-input computational agreement is not independent calibration. No return-period flood, approved design discharge, hydraulic capacity, freeboard, scour depth, foundation or structural adequacy has been established.

This public repository contains selected maps, figures and aggregate findings. Private model databases, raw rainfall, restricted GIS and survey data, proprietary drawings and new computational scripts are excluded from this update. Evidence is the reported local computational output from 9–11 December 2026; the underlying datasets have not been independently rerun for this documentation.

**Attribution:** Copernicus GLO-30; GRASS GIS; [ESA WorldCover](https://esa-worldcover.org/en/data-access); [HYSOGs250m](https://doi.org/10.3334/ORNLDAAC/1566); NASA GPM IMERG V07; USACE HEC-HMS and HEC-DSS; NRCS SCS methodology; [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).
