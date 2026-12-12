# Maraval Water Treatment Plant — Bridge Engineering Design

### Integrated geospatial, hydrological, hydraulic and structural engineering assessment

**Engineering investigation:** Rheal Thomas  
**Study area:** Maraval, Trinidad and Tobago  
**Research checkpoint:** 11 December 2026  
**Status:** Preliminary Engineering Assessment — Design Verification Pending

## 1. Executive summary and project purpose

The investigation supports preliminary engineering of a proposed crossing over the Maraval River providing access towards the Maraval Water Treatment Plant. The objective is to develop an evidence-based basis for flood conveyance, crossing hydraulics, foundation and structural design, durability and access requirements. The project has progressed from watershed characterization to historical rainfall-runoff modelling and cross-model computational verification.

The retained catchment is 13.1076 km². Five complete IMERG years (2020–2024) yielded 263,088 source records, 87,696 weighted half-hour intervals and 35 annual maxima. Nine Python and nine HEC-HMS historical simulations have been compared over 1,386 scenario-interval pairs. Three additional one-hour recession reruns confirmed runoff recovery. The largest tested native HEC-HMS peak is 89.793 m³/s (six-hour upper case). These historical sensitivity estimates are not adopted design floods.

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

All nine scenarios use five-minute steps, SCS CN loss, standard SCS unit hydrograph (PRF 484), no separate impervious fraction and no baseflow. Native instantaneous discharge is distinct from interval-average flow.

| Rainfall duration / scenario | Native HMS peak (m³/s) | Python mean peak (m³/s) | HMS estimated mean peak (m³/s) | Difference (%) | RMSE (m³/s) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 h / Lower | 25.389 | 23.814 | 25.349 | +6.448 | 1.225 |
| 1 h / Reference | 34.576 | 32.647 | 34.511 | +5.711 | 1.488 |
| 1 h / Upper | 52.710 | 50.655 | 52.491 | +3.626 | 1.829 |
| 6 h / Lower | 63.851 | 65.524 | 63.803 | -2.626 | 0.967 |
| 6 h / Reference | 73.771 | 75.409 | 73.631 | -2.357 | 1.038 |
| 6 h / Upper | 89.793 | 91.267 | 89.532 | -1.901 | 1.179 |
| 24 h / Lower | 52.052 | 51.312 | 51.872 | +1.092 | 0.642 |
| 24 h / Reference | 63.452 | 62.955 | 63.101 | +0.233 | 0.684 |
| 24 h / Upper | 82.703 | 83.464 | 82.579 | -1.060 | 0.733 |

![Nine-scenario flood peaks](04_Hydrological_Analysis/Historical_Storm_Figures/24_Maraval_Nine_Scenario_Peaks.png)

![Historical hydrograph response](04_Hydrological_Analysis/Historical_Storm_Figures/25_Maraval_Historical_Hydrograph_Response.png)

## 6. Cross-model computational verification

Adjacent HEC-HMS endpoint values are averaged for comparison with Python interval means. The six-hour window produces the largest peak in all three coupled scenarios in both implementations. Matched peak differences range from -2.626% to +6.448%; RMSE ranges from 0.642 to 1.829 m³/s. Absolute matched-window volume differences do not exceed 0.5375%. Matched peak endpoints agree within five minutes. This is shared-input computational consistency, not independent calibration or a quantified prediction uncertainty.

| Duration / scenario | Common intervals | Python volume (m³) | HMS volume (m³) | Difference (%) | MAE (m³/s) | Max abs residual (m³/s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 h / Lower | 42 | 97,355.80 | 96,832.53 | -0.537482 | 0.976 | 2.737 |
| 1 h / Reference | 42 | 126,690.47 | 126,381.60 | -0.243796 | 1.179 | 3.436 |
| 1 h / Upper | 42 | 182,313.10 | 182,258.97 | -0.029690 | 1.402 | 4.160 |
| 6 h / Lower | 102 | 459,440.10 | 459,371.35 | -0.014965 | 0.660 | 2.141 |
| 6 h / Reference | 102 | 524,356.27 | 524,317.23 | -0.007446 | 0.705 | 2.291 |
| 6 h / Upper | 102 | 633,101.79 | 633,094.79 | -0.001107 | 0.762 | 3.611 |
| 24 h / Lower | 318 | 850,169.62 | 850,018.33 | -0.017795 | 0.316 | 3.631 |
| 24 h / Reference | 318 | 935,452.46 | 935,375.85 | -0.008190 | 0.323 | 3.697 |
| 24 h / Upper | 318 | 1,072,038.09 | 1,072,026.06 | -0.001123 | 0.333 | 3.815 |

![Matched runoff volumes](04_Hydrological_Analysis/Historical_Storm_Figures/26_Maraval_Matched_Runoff_Volumes.png)

![Numerical discrepancies](04_Hydrological_Analysis/Historical_Storm_Figures/27_Maraval_Cross_Model_Error.png)

### One-hour recession convergence

For the one-hour cases, zero-rainfall recession was extended from 150 to 330 minutes (43 to 79 instantaneous samples). All original discharge samples were unchanged; final discharge is zero in all three cases. The recovered volumes reconcile with effective rainfall volume to numerical precision. Extended volume results are separate from original matched-window comparisons.

| Scenario | Original volume (m³) | Extended volume (m³) | Recovered volume (m³) | Extended vs Python full (%) | Final flow (m³/s) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Lower | 96,832.53 | 97,358.00 | 525.47 | +0.002260 | 0.000 |
| Reference | 126,381.60 | 126,689.72 | 308.12 | -0.000591 | 0.000 |
| Upper | 182,258.97 | 182,312.12 | 53.14 | -0.000541 | 0.000 |

![Recession convergence](04_Hydrological_Analysis/Historical_Storm_Figures/28_Maraval_Recession_Convergence.png)

The 60-minute and 1440-minute windows overlap on 5 October 2022 and are not independent events. The 360-minute window is from 27 June 2023. Comparisons use source-aligned elapsed time: the earlier six-hour HMS control retained Trinidad local-time metadata while the input clock labels were taken from UTC rainfall. Absolute physical timestamps require confirmation before field comparison. Original five-minute common windows are retained; six-hour and 24-hour recession tails have not been extended. No design discharge or return period is adopted.

## 7. Engineering workflow

```mermaid
flowchart TD
 A[Terrain and D8 drainage] --> B[Catchment and outlet checks]
 B --> C[Land cover, soils, CN and lag]
 C --> D[Five-year rainfall assessment]
 D --> E[Nine Python simulations]
 E --> F[Nine HEC-HMS runs and matched verification]
 F --> G[Recession checks and field verification]
 G --> H[Frequency analysis and design discharge]
 H --> I[HEC-RAS bridge hydraulics]
 I --> J[Scour and geotechnical assessment]
 J --> K[Structural design and independent review]
 classDef done fill:#e7f3e8,stroke:#428653,color:#153b20
 class A,B,C,D,E,F done
```

## 8. Engineering atlas and technical documentation

The atlas comprises 28 numbered figures. Figures 01–09 cover spatial and hydrological characterization; Figures 10–28 cover rainfall and flood modelling. The earlier figures remain available as historical checkpoints.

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

### Historical hydrology — Figures 10–28

[View all 19 rainfall and flood modelling figures](04_Hydrological_Analysis/Historical_Storm_Figures/README.md)

| Technical report | Scope |
|---|---|
| [Preliminary GIS and Catchment Assessment](03_GIS_Mapping/Preliminary_GIS_Results.md) | Terrain, D8 drainage, catchment, morphometry and maps 01–03 |
| [Preliminary Hydrological Assessment](03_GIS_Mapping/Hydrological_Atlas/README.md) | Outlet screening, land cover, soil and CN lookup assumptions, hypothetical runoff and response-time calculations |
| [Historical Rainfall and HEC-HMS Assessment](04_Hydrological_Analysis/Historical_Rainfall_HEC_HMS_Assessment.md) | Rainfall processing, Python runs, HEC-HMS configuration, DSS verification, nine-scenario results and residual analysis |

## 9. Development roadmap

| Workstream | Status |
|---|---|
| GIS, drainage, outlet sensitivity, land cover, soils and CN | Preliminary computational work complete |
| Historical rainfall 2020–2024 | Five years processed; gauge comparison pending |
| Python historical modelling | 9 of 9 planned simulations computed |
| HEC-HMS historical modelling | 9 of 9 planned simulations computed; three additional recession reruns passed |
| Matched hydrograph verification | All nine scenarios checked; 1,386 scenario-interval pairs |
| Individual CN, abstraction and lag sensitivity | Pending |
| Long-term rainfall / frequency analysis | Pending; 2001–2019 not yet processed |
| Survey, measured flow calibration, design criteria and adopted discharge | Pending |
| HEC-RAS, opening, afflux, freeboard, scour and geotechnical analysis | Pending |
| Structural design, drawings, quantities and independent review | Pending |

## 10. Software, evidence and limitations

QGIS 3.44.16, GRASS GIS 8.5, GDAL 3.13.3, Python/PyQGIS, HEC-HMS 4.14, HEC-DSS and PowerShell/Jython support the completed computational work. HEC-RAS and structural software are planned for subsequent stages.

The 30 m surface model is not a surveyed channel or bare-earth model. Vertical datum, outlet location and channel geometry require field verification. WorldCover 2021 may not reflect recent development; built-up land is not directly connected impervious area. Resampling the approximately 250 m soil product to a 10 m grid adds no new soil information. The satellite rainfall series requires ground-gauge assessment; five years of annual maxima are not sufficient to establish a defensible design-frequency analysis alone. Historical windows can overlap and are not necessarily complete storms. Each event starts with fresh initial abstraction; antecedent moisture adjustment, baseflow and explicit channel routing are excluded. Lower, reference and upper cases are coupled parameter scenarios, not statistical confidence bounds. Shared-input computational agreement is not independent calibration. No return-period flood, approved design discharge, hydraulic capacity, freeboard, scour depth, foundation or structural adequacy has been established.

This public repository contains selected maps, figures and aggregate findings. Private model databases, raw rainfall, restricted GIS and survey data, proprietary drawings and new computational scripts are excluded from this update. Evidence is the reported local computational output from 9–11 December 2026; the underlying datasets have not been independently rerun for this documentation.

**Attribution:** Copernicus GLO-30; GRASS GIS; [ESA WorldCover](https://esa-worldcover.org/en/data-access); [HYSOGs250m](https://doi.org/10.3334/ORNLDAAC/1566); NASA GPM IMERG V07; USACE HEC-HMS and HEC-DSS; NRCS SCS methodology; [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).
