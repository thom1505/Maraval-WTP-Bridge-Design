# Maraval Water Treatment Plant â€” Bridge Engineering Design

### Integrated Geospatial, Hydrological, Hydraulic and Structural Engineering Assessment

![QGIS](https://img.shields.io/badge/QGIS-3.44-green)
![GRASS GIS](https://img.shields.io/badge/GRASS_GIS-8.5-green)
![GDAL](https://img.shields.io/badge/GDAL-3.13-blue)
![Status](https://img.shields.io/badge/Status-Preliminary-orange)

**Engineering project:** Rheal Thomas  
**Study area:** Maraval, Trinidad and Tobago  
**Research checkpoint:** 10 December 2026  
**Current stage:** Historical rainfall-runoff modelling and first HEC-HMS computational verification completed.

> **PRELIMINARY â€” NOT FOR CONSTRUCTION.** Internal computational checks are complete for the selected basin. Independent physical verification and engineering design remain outstanding.


## Historical Rainfall and HEC-HMS Results - 10 December 2026

The first HEC-HMS historical flood simulation has
been completed and numerically compared with the
independently implemented Python rainfall-runoff model.

| Engineering result | Value |
|---|---:|
| Verified historical rainfall years | 2020-2024 |
| Source rainfall observations | 263,088 |
| Weighted rainfall intervals | 87,696 |
| Annual rainfall maxima | 35 |
| Python historical simulations | 9 |
| HEC-HMS historical simulations verified | 1 |
| Selected storm rainfall | 84.660425 mm |
| Python reference peak | 75.408523 m3/s |
| HEC-HMS reference peak | 73.770797 m3/s |
| Peak discharge difference | -2.171805% |
| Runoff volume difference | -0.007446% |
| HEC-HMS runoff volume | 524317.230494 m3 |

The results establish computational consistency,
not independent field validation or an approved
bridge design discharge.

[Read the detailed historical rainfall and HEC-HMS assessment](04_Hydrological_Analysis/Historical_Rainfall_HEC_HMS_Assessment.md)

## 1. Project overview

This project develops an integrated engineering assessment for a proposed bridge crossing over the Maraval River providing access towards the Maraval Water Treatment Plant. The objective is to establish an evidence-based design that considers flood conveyance, hydraulic performance, structural safety, durability and access requirements.

The investigation progresses from watershed characterization and rainfall-runoff analysis to hydraulic modelling, bridge opening and deck elevation assessment, scour and foundation investigation, structural design and construction documentation.

## 2. Engineering results at a glance

| Engineering indicator | Preliminary result |
|---|---:|
| **Terrain and catchment** | |
| Contributing catchment area | **13.1076 kmÂ² (1,310.76 ha)** |
| Terrain grid / catchment cells | 30 m / 14,564 |
| Raster-derived perimeter | 20.82 km |
| Minimum / maximum surface elevation | 52.24 / 653.63 m |
| Catchment relief | 601.40 m |
| Mean / median terrain slope | 39.54 / 38.73% |
| Longest modelled drainage path | 7.328 km |
| Flow-path elevation drop / endpoint gradient | 590.41 m / 8.057% |
| **Outlet sensitivity** | |
| Candidate cells tested / screened | 29 / 5 |
| Screened catchment area range | 12.9519â€“13.1328 kmÂ² |
| Maximum absolute area variation | 1.188% |
| **Land cover and soils** | |
| Tree cover / built-up / grassland | 78.085 / 13.125 / 8.743% |
| Shrubland / bare or sparse vegetation | 0.036 / 0.011% |
| Hydrological soil group C | 2.938% |
| Hydrological soil group D | 84.215% |
| Hydrological soil group D/D | 12.848% |
| Combined group D and D/D | 97.062% |
| **Runoff and catchment response** | |
| Lower / reference / upper weighted Curve Number | 78.127 / 81.007 / 85.378 |
| Hypothetical rainfall-runoff comparisons | 24 |
| Reference direct runoff at 150 mm hypothetical rainfall | 96.723 mm / 1,267,801 mÂ³ |
| Empirical time of concentration | 48.67â€“68.13 min |
| Empirical basin lag | 29.20â€“40.88 min |
| Reference NRCS basin lag | 37.39 min |
| **Documentation** | |
| Published engineering maps / analytical charts | 7 / 2 |
| Detailed technical reports | 2 |

## 3. Engineering methodology

```mermaid
flowchart TD
    A[Copernicus GLO-30 surface model] --> B[Terrain derivatives and D8 drainage]
    B --> C[Catchment delineation and morphometry]
    C --> D[Outlet sensitivity and internal checks]
    D --> E[Land cover and hydrological soils]
    E --> F[Curve Number and runoff scenarios]
    F --> G[Empirical response time]
    G --> H[Survey verification and design rainfall]
    H --> I[HEC-HMS rainfall-runoff modelling]
    I --> J[HEC-RAS river and crossing hydraulics]
    J --> K[Scour and geotechnical assessment]
    K --> L[Structural design and independent review]
    classDef done fill:#e7f3e8,stroke:#428653,color:#153b20
    classDef next fill:#fff3d8,stroke:#b58a32,color:#533d10
    class A,B,C,D,E,F,G done
    class H next
```

Green nodes denote completed preliminary computational work; the remaining stages are outstanding. Physical verification is required throughout subsequent design development.

## 4. Engineering map gallery

### 4.1 Terrain and catchment mapping

#### Figure 01 â€” Project location and regional terrain

Establishes the geographic setting and regional terrain and drainage context.

![Maraval bridge location map](03_GIS_Mapping/Location_Map/01_Maraval_Bridge_Location_Map.png)

[PDF export](03_GIS_Mapping/Location_Map/01_Maraval_Bridge_Location_Map.pdf)

#### Figure 02 â€” Preliminary catchment delineation

Presents the upstream contributing area derived from the D8 drainage-direction grid.

![Preliminary catchment delineation](03_GIS_Mapping/Catchment_Map/02_Maraval_Catchment_With_Bridge.png)

[PDF export](03_GIS_Mapping/Catchment_Map/02_Maraval_Catchment_With_Bridge.pdf)

#### Figure 03 â€” Integrated terrain, drainage, roads and localities

Combines the regional catchment, terrain, named roads and localities, and an enlarged vicinity inset.

![Integrated catchment and access roads](03_GIS_Mapping/Integrated_Map/03_Maraval_Integrated_Catchment_Map.png)

[PDF export](03_GIS_Mapping/Integrated_Map/03_Maraval_Integrated_Catchment_Map.pdf)

### 4.2 Hydrological characterization

#### Figure 04 â€” Outlet sensitivity

Compares local drainage candidates against the retained catchment baseline.

![Outlet sensitivity](03_GIS_Mapping/Hydrological_Atlas/04_Maraval_Outlet_Sensitivity.png)

[PDF export](03_GIS_Mapping/Hydrological_Atlas/04_Maraval_Outlet_Sensitivity.pdf)

#### Figure 05 â€” Land-cover classification

Shows the ESA WorldCover 2021 classification within the retained catchment.

![Land cover](03_GIS_Mapping/Hydrological_Atlas/05_Maraval_Land_Cover.png)

[PDF export](03_GIS_Mapping/Hydrological_Atlas/05_Maraval_Land_Cover.pdf)

#### Figure 06 â€” Hydrological soil groups

Shows the regional HYSOGs250m classifications aligned with the land-cover analysis grid.

![Hydrological soils](03_GIS_Mapping/Hydrological_Atlas/06_Maraval_Hydrological_Soils.png)

[PDF export](03_GIS_Mapping/Hydrological_Atlas/06_Maraval_Hydrological_Soils.pdf)

#### Figure 07 â€” Spatial Curve Number

Shows the exploratory reference CN scenario derived from the land-coverâ€“soil intersection.

![Curve Number](03_GIS_Mapping/Hydrological_Atlas/07_Maraval_Reference_Curve_Number.png)

[PDF export](03_GIS_Mapping/Hydrological_Atlas/07_Maraval_Reference_Curve_Number.pdf)

### 4.3 Runoff and response-time analysis

#### Figure 08 â€” Rainfall-runoff sensitivity

Compares calculated direct runoff across three CN scenarios and eight hypothetical rainfall depths.

![Runoff sensitivity](03_GIS_Mapping/Hydrological_Atlas/08_Maraval_Rainfall_Runoff_Sensitivity.png)

[PDF export](03_GIS_Mapping/Hydrological_Atlas/08_Maraval_Rainfall_Runoff_Sensitivity.pdf)

#### Figure 09 â€” Catchment response time

Compares Kirpich and NRCS empirical time-of-concentration and basin lag estimates.

![Response time](03_GIS_Mapping/Hydrological_Atlas/09_Maraval_Response_Time_Comparison.png)

[PDF export](03_GIS_Mapping/Hydrological_Atlas/09_Maraval_Response_Time_Comparison.pdf)

## 5. Computational verification

| Verification check | Reported outcome |
|---|---|
| Regional drainage raster readability and grid/CRS alignment | Passed |
| Unexpected regional drainage-direction codes | 0 |
| Catchment cells connected to one terminal cell | 14,564 of 14,564 (100%) |
| Baseline accumulation and reconstructed basin mask | Exact agreement |
| Negative accumulation cells within selected basin | 0 |
| DEM, slope and accumulation coverage within basin | 100% each |
| Selected basin touches regional raster boundary | No |
| Repeat outlet sensitivity summaries | Identical |
| Land-cover and soil assignment coverage | 100% each |
| Land-coverâ€“soil intersection area reconciliation | Passed |
| CN assignment | 131,076 cells; matches reported baseline |

These internal checks establish numerical consistency for the selected computational baseline, not independent physical accuracy. Regional negative accumulation values occur outside the retained basin. No new outlet was selected during sensitivity testing.

## 6. Engineering interpretation

The local outlet sensitivity results support retaining the existing computational basin for exploratory modelling, pending survey confirmation. Steep terrain, substantial relief and the predominance of soil groups D and D/D warrant investigation of potentially rapid runoff, even where tree cover is extensive.

The Curve Number experiments quantify sensitivity to assumed vegetation condition and built-up imperviousness under average antecedent runoff conditions. Distributed and composite CN calculations give similar total runoff depths for the larger hypothetical storms tested; this supports investigating a lumped model initially but does not establish equivalent peak discharges or timing.

The empirical response-time calculations provide starting scenarios for model testing, not calibrated design values. Subsequent hydraulic investigations should evaluate conveyance, water levels, velocity, afflux, debris, sediment transport, scour and foundation conditions before crossing dimensions are adopted.

## 7. Technical documentation

| Report | Scope |
|---|---|
| [Preliminary GIS and Catchment Assessment](03_GIS_Mapping/Preliminary_GIS_Results.md) | Terrain, D8 drainage, catchment delineation, morphometry, longitudinal profile and Maps 01â€“03 |
| [Preliminary Hydrological Assessment](03_GIS_Mapping/Hydrological_Atlas/README.md) | Outlet screening, land-cover and soil statistics, CN lookup assumptions, all 24 runoff comparisons, response-time calculations and Figures 04â€“09 |

Detailed tables, calculation methods and phase-specific evidence are retained in these reports rather than repeated on the homepage.

## 8. Software and data environment

| Tool or dataset | Engineering application | Status |
|---|---|---|
| QGIS 3.44.16 | GIS analysis and cartography | Used |
| GRASS GIS 8.5 | Terrain drainage and watershed modelling | Used |
| GDAL 3.13.3 | Raster processing | Used |
| Python / PyQGIS | Computational workflows and map generation | Used locally |
| Copernicus GLO-30 DSM | Regional surface elevation (30 m working grid) | Used |
| OpenStreetMap | Named roads and localities | Used |
| ESA WorldCover 2021 v200 | Land-cover classification (10 m analysis grid) | Used |
| HYSOGs250m | Hydrological soil groups (approx. 250 m source resolution) | Used |
| NRCS Curve Number tables | Exploratory rainfall-loss parameters | Used |
| HEC-HMS 4.14 | Historical rainfall-runoff modelling | First simulation completed |
| HEC-RAS | River and bridge hydraulics | Planned |
| Structural analysis and CAD software | Detailed design and documentation | To be confirmed |

**Horizontal CRS:** WGS 84 / UTM zone 20N (EPSG:32620). Vertical datum compatibility remains to be verified.

## 9. Development roadmap

### Completed preliminary investigations

- [x] Terrain preparation and D8 drainage analysis
- [x] Catchment delineation, morphometry and longitudinal profile
- [x] Local outlet sensitivity and internal numerical checks
- [x] Land-cover and hydrological soil characterization
- [x] Spatial Curve Number and rainfall-runoff scenarios
- [x] Empirical response-time screening
- [x] Engineering maps, analytical charts and technical documentation

### Next â€” hydrology and hydraulics

- [ ] Independent outlet, topographic and channel survey verification
- [ ] Local rainfall data acquisition and intensity-duration-frequency analysis
- [ ] Applicable design criteria and return-period selection
- [ ] Hydrological subcatchment development and travel-time assessment
- [x] First HEC-HMS historical rainfall-runoff simulation
- [ ] Additional HEC-HMS sensitivity simulations and field calibration
- [ ] Design hydrograph development
- [ ] HEC-RAS hydraulic modelling and validation
- [ ] Bridge opening, afflux, deck elevation and freeboard assessment

### Subsequent â€” detailed engineering design

- [ ] Scour and geotechnical investigations
- [ ] Foundation and structural analysis
- [ ] Drawings, specifications, quantities and cost estimates
- [ ] Independent engineering review and approval

## 10. Limitations, data governance and attribution

- The 30 m surface model is not a detailed bare-earth or river-bed survey; modelled drainage gradients are not surveyed channel slopes.
- The 2021 land-cover product may not represent current development. Built-up coverage is not directly connected impervious area. Resampling approximately 250 m soil data to 10 m adds no new soil detail.
- CN and lag scenarios are exploratory assumptions, not calibrated parameters or confidence intervals. Earlier hypothetical rainfall scenarios and recent historical satellite rainfall simulations are exploratory; no return-period rainfall, design discharge, validated flood level, scour depth, bridge opening, foundation capacity or structural adequacy has been established.
- This public repository presents selected maps and aggregate findings. Restricted survey records, proprietary drawings, private GIS datasets and new computational scripts remain outside this update. Disclosure permissions must be respected.
- Results are based on the reported project computational outputs. The underlying local datasets and scripts have not been independently rerun for this summary.

**Sources:** project computational checkpoint dated 9 December 2026; Copernicus GLO-30; GRASS GIS; [ESA WorldCover](https://esa-worldcover.org/en/data-access); [HYSOGs250m](https://doi.org/10.3334/ORNLDAAC/1566); [HEC-HMS Curve Number tables](https://www.hec.usace.army.mil/confluence/hmsdocs/hmstrm/cn-tables); Â© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).



## Historical Rainfall and Flood Modelling Figures

Figures 10-13 extend the engineering atlas with:

- Annual catchment rainfall, 2020-2024.
- Historical maximum rainfall depth-duration analysis.
- Python and HEC-HMS flood sensitivity comparison.
- Rainfall water balance and runoff verification.

[View the historical hydrology figure gallery](04_Hydrological_Analysis/Historical_Storm_Figures/README.md)

![Historical flood sensitivity](04_Hydrological_Analysis/Historical_Storm_Figures/12_Maraval_Historical_Peak_Sensitivity.png)


## Historical Flood Hydrograph Verification

**Preliminary Engineering Assessment - Design Verification Pending**

The Python and HEC-HMS reference hydrographs were
compared across 102 matched five-minute intervals
for the historical storm of 27 June 2023.

| Verification metric | Result |
|---|---:|
| Historical rainfall | 84.660425 mm |
| Matched intervals | 102 |
| Python interval-average peak | 75.408523 m3/s |
| HEC-HMS interval-average peak | 73.630917 m3/s |
| HEC-HMS instantaneous peak | 73.770797 m3/s |
| RMSE | 1.037935 m3/s |
| MAE | 0.705040 m3/s |
| Mean signed difference | -0.001276 m3/s |
| Maximum absolute difference | 2.290564 m3/s |
| Runoff volume difference | -0.007446% |

### Comparative flood hydrographs

![Comparative flood hydrographs](04_Hydrological_Analysis/Historical_Storm_Figures/15_Maraval_Comparative_Hydrographs.png)

### Historical flood sensitivity

![Flood sensitivity](04_Hydrological_Analysis/Historical_Storm_Figures/18_Maraval_Flood_Scenarios.png)

[View the complete historical hydrology gallery](04_Hydrological_Analysis/Historical_Storm_Figures/README.md)

These results demonstrate shared-input computational
consistency, not independent field calibration.

