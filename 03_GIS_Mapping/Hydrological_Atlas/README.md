# Maraval WTP Bridge — Preliminary Hydrological Assessment

### Phase 5–7B | Catchment verification, land cover, soils, runoff and response time

**Engineering project:** Rheal Thomas  
**Study area:** Maraval, Trinidad and Tobago  
**Computational checkpoint:** 9 December 2026  
**Status:** Exploratory — not for construction

> The results establish a preliminary hydrological basis for subsequent modelling. No design flood discharge, design Curve Number, calibrated response time or bridge dimensions have been adopted.

## Executive summary

The retained contributing catchment covers **13.1076 km²**. Local outlet sensitivity testing reconstructed the original catchment exactly and found a maximum absolute area change of **1.188%** among five screened drainage candidates. The ESA WorldCover 2021 classification indicates predominantly tree cover (78.085%), while HYSOGs250m assigns 97.062% of the area to hydrological soil groups D and D/D. Together with the steep terrain, these regional soil classifications indicate the need to investigate potentially substantial runoff under intense rainfall.

Three exploratory Curve Number (CN) scenarios were derived from the spatial land-cover–soil intersection. Area-weighted CN values range from 78.127 to 85.378, with a reference value of 81.007. Twenty-four hypothetical rainfall-runoff combinations and four empirical response-time estimates have been evaluated. The next priorities are physical catchment verification, local rainfall frequency analysis and development of a rainfall-runoff model.

## Engineering indicators

| Indicator | Preliminary result |
|---|---:|
| Catchment area | 13.1076 km² |
| Native catchment grid | 30 m |
| Catchment cells | 14,564 |
| Longest modelled drainage path | 7.328 km |
| Path endpoint gradient | 8.057% |
| Mean catchment slope | 39.539% |
| Outlet candidates tested / screened | 29 / 5 |
| Maximum absolute screened area variation | 1.188% |
| Land-cover and soil assignment coverage | 100% |
| Analysis cells | 131,076 |
| Lower / reference / upper weighted CN | 78.127 / 81.007 / 85.378 |
| Rainfall-runoff experiments | 24 |
| Empirical time of concentration | 48.67–68.13 min |
| Empirical basin lag | 29.20–40.88 min |
| Physical validation | Outstanding |

## Phase 5 — Outlet sensitivity

The 30 m D8 baseline was reconstructed and compared with the original basin mask and outlet accumulation. The search evaluated 29 cells within 90 m of the original outlet. Five candidates (including the original) met the screening rules: modelled stream membership, same D8 upstream/downstream relation, positive accumulation of at least 500 cells, exact agreement between traced area and accumulation, complete coverage, absence of negative accumulation and no outer-grid contact.

| Screening result | Value |
|---|---:|
| Baseline area | 13.1076 km² |
| Minimum screened area | 12.9519 km² |
| Maximum screened area | 13.1328 km² |
| Range | 0.1809 km² |
| Maximum absolute change | 1.18786% |
| Exact baseline mask match | Passed |
| Baseline accumulation agreement | Passed |
| New outlet selected | No |

The two reported runs returned identical summaries. The screened area range is a local sensitivity result, not a statistical confidence interval or proof of the physical outlet location.

### Map 04 — Outlet sensitivity

![Outlet sensitivity](04_Maraval_Outlet_Sensitivity.png)

[PDF export](04_Maraval_Outlet_Sensitivity.pdf)

## Phase 6A — Land cover

ESA WorldCover 2021 v200 was reprojected to a 10 m metric analysis grid using nearest-neighbour resampling and masked to the retained 30 m catchment. Each retained 30 m cell corresponds to nine 10 m analysis cells. All 131,076 analysis cells received a recognised class.

| Class | Cells | Area (km²) | Share (%) |
|---|---:|---:|---:|
| Tree cover | 102,351 | 10.2351 | 78.0852 |
| Built-up | 17,204 | 1.7204 | 13.1252 |
| Grassland | 11,460 | 1.1460 | 8.7430 |
| Shrubland | 47 | 0.0047 | 0.0359 |
| Bare or sparse vegetation | 14 | 0.0014 | 0.0107 |
| Total | 131,076 | 13.1076 | 100.0000 |

Built-up classification is not a measurement of directly connected impervious area. The source represents 2021 land-cover conditions and requires field and recent-imagery verification.

### Map 05 — Land cover

![Land cover](05_Maraval_Land_Cover.png)

[PDF export](05_Maraval_Land_Cover.pdf)

## Phase 6B — Hydrological soil groups

The HYSOGs250m categorical raster was aligned to the 10 m analysis grid and intersected with land cover. The soil source has a nominal resolution of approximately 250 m; resampling facilitates area reconciliation but creates no additional soil information.

| Group | Cells | Area (km²) | Share (%) |
|---|---:|---:|---:|
| C | 3,851 | 0.3851 | 2.9380 |
| D | 110,385 | 11.0385 | 84.2145 |
| D/D | 16,840 | 1.6840 | 12.8475 |
| Total | 131,076 | 13.1076 | 100.0000 |

### Land-cover–soil intersection (km²)

| Land cover | C | D | D/D |
|---|---:|---:|---:|
| Tree cover | 0.2512 | 9.0595 | 0.9244 |
| Shrubland | 0 | 0.0047 | 0 |
| Grassland | 0.0062 | 0.9291 | 0.2107 |
| Built-up | 0.1277 | 1.0443 | 0.5484 |
| Bare or sparse | 0 | 0.0009 | 0.0005 |

Area reconciliation passed. D and D/D account for 97.062% of the catchment; this suggests high regional runoff potential but does not establish actual local infiltration rates or soil conditions.

### Map 06 — Hydrological soil groups

![Hydrological soil groups](06_Maraval_Hydrological_Soils.png)

[PDF export](06_Maraval_Hydrological_Soils.pdf)

## Phase 6C — Spatial Curve Number and runoff sensitivity

The scenario CN lookup uses NRCS reference values and exploratory proxies for vegetation condition and built-up imperviousness. D/D is treated as D for runoff calculations. All scenarios use average antecedent runoff condition (II) and an initial abstraction ratio of 0.2.

| Land cover | Lower CN (C / D) | Reference CN (C / D) | Upper CN (C / D) |
|---|---|---|---|
| Tree cover | 70 / 77 | 73 / 79 | 77 / 83 |
| Shrubland | 65 / 73 | 70 / 77 | 77 / 83 |
| Grassland | 74 / 80 | 79 / 84 | 86 / 89 |
| Built-up | 80 / 85 | 90 / 92 | 98 / 98 |
| Bare soil | 91 / 94 | 91 / 94 | 91 / 94 |

| Scenario | Area-weighted CN | Assumption |
|---|---:|---|
| Lower | 78.127 | Good vegetation condition; residential 25% impervious proxy |
| Reference | 81.007 | Fair vegetation condition; residential 65% impervious proxy |
| Upper | 85.378 | Poor vegetation condition; built-up treated as connected impervious stress test |

These are assumptions for sensitivity testing, not measured imperviousness or probabilistic confidence limits.

### Map 07 — Reference spatial Curve Number

![Reference Curve Number](07_Maraval_Reference_Curve_Number.png)

[PDF export](07_Maraval_Reference_Curve_Number.pdf)

### Rainfall-runoff calculations

For CN in the conventional NRCS formulation, potential retention S = 25400/CN − 254 (mm). With initial abstraction Ia = 0.2S, direct runoff Q = (P − Ia)²/(P − Ia + S) when P > Ia, otherwise Q = 0. Distributed runoff is calculated by applying this relation to each land-cover–soil combination and area-weighting the resulting runoff depths. The composite method applies the relation once to the area-weighted CN.

| Hypothetical rainfall (mm) | Lower distributed runoff (mm) | Reference distributed runoff (mm) | Upper distributed runoff (mm) |
|---:|---:|---:|---:|
| 25 | 1.568 | 2.888 | 5.656 |
| 50 | 12.185 | 15.506 | 21.288 |
| 75 | 28.213 | 33.036 | 40.971 |
| 100 | 47.073 | 53.026 | 62.539 |
| 150 | 89.206 | 96.723 | 108.368 |
| 200 | 134.377 | 142.915 | 155.924 |
| 250 | 181.109 | 190.364 | 204.320 |
| 300 | 228.751 | 238.536 | 253.185 |

For hypothetical rainfall of 150 mm, the reference distributed runoff is approximately 1,267,801 m³, or 64.5% of rainfall volume. At that rainfall depth, the distributed and composite reference runoff depths differ by approximately 0.241 mm. Similar total runoff volumes do not imply identical hydrograph timing or peak discharge.

### Figure 08 — Rainfall-runoff sensitivity

![Rainfall-runoff sensitivity](08_Maraval_Rainfall_Runoff_Sensitivity.png)

[PDF export](08_Maraval_Rainfall_Runoff_Sensitivity.pdf)

## Phase 7A — Empirical response time

The Kirpich screening uses the reported 7,328.38 m drainage length and endpoint slope of 0.080565 m/m. NRCS lag estimates use the same length in feet, mean watershed slope of 39.5388% and the scenario CN values. Basin lag and time of concentration are related by the exploratory SCS relation lag = 0.6 Tc.

| Method | Time of concentration (min) | Lag (min) |
|---|---:|---:|
| Kirpich | 48.67 | 29.20 |
| NRCS lower | 68.13 | 40.88 |
| NRCS reference | 62.31 | 37.39 |
| NRCS upper | 53.81 | 32.29 |

Method applicability for this catchment size and slope, the actual drainage path, and the contributions of sheet, shallow concentrated and channel flow remain to be assessed. These estimates are not calibrated or adopted design parameters.

### Figure 09 — Response-time comparison

![Response time](09_Maraval_Response_Time_Comparison.png)

[PDF export](09_Maraval_Response_Time_Comparison.pdf)

## Computational verification

- [x] Exact original basin mask reconstruction and accumulation agreement
- [x] Repeat outlet screening summaries agree
- [x] Complete land-cover and soil assignment coverage
- [x] All intersection counts reconcile to the retained area
- [x] Curve Number assignment matches the reported intersection baseline
- [x] 24 hypothetical rainfall-runoff combinations
- [x] Four empirical response-time estimates
- [ ] Independent survey and physical catchment validation
- [ ] Approved design rainfall and return periods
- [ ] Hydrological and hydraulic calibration

These are reported internal checks from the project console outputs. They are not independent validation of terrain, soil, land cover, runoff or hydraulic predictions.

## Development roadmap

```mermaid
flowchart TD
    A[Terrain and drainage baseline] --> B[Outlet sensitivity]
    B --> C[Land cover and soil intersection]
    C --> D[CN and runoff sensitivity]
    D --> E[Empirical response time]
    E --> F[Local rainfall frequency and IDF data]
    F --> G[HEC-HMS model and calibration]
    G --> H[HEC-RAS hydraulic assessment]
    H --> I[Scour and geotechnical assessment]
    I --> J[Structural design and engineering review]
```

Next steps: obtain suitable local rainfall records and official design criteria; verify the watershed and channel geometry through survey; delineate hydrological subcatchments where justified; test loss, transform and routing assumptions; and calibrate against available observations before adopting design hydrographs. Hydraulic and structural design remain subsequent phases.

## Sources and limitations

- Project computational console reports for Phases 5, 6A–6C and 7A, dated 9 December 2026; source rasters were not independently rerun for this write-up.
- [ESA WorldCover 2021 v200](https://esa-worldcover.org/en/data-access): land-cover data.
- [HYSOGs250m](https://doi.org/10.3334/ORNLDAAC/1566): regional hydrological soil group data.
- [HEC-HMS Technical Reference — Curve Number tables](https://www.hec.usace.army.mil/confluence/hmsdocs/hmstrm/cn-tables): CN reference values; local condition proxies are project assumptions.
- Copernicus GLO-30 DSM; GRASS GIS D8 drainage workflow; © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL, for geographic context.
- [Earlier preliminary GIS assessment](../Preliminary_GIS_Results.md).

All rainfall depths are hypothetical. No rainfall frequency, peak discharge, inundation extent, scour depth, bridge opening or structural capacity has been established. This public checkpoint contains selected figure exports and aggregate findings only; private source data and Python scripts are not part of the publication.

**PRELIMINARY — NOT FOR CONSTRUCTION.**
