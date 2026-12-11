# Maraval WTP Bridge - Historical Rainfall and Hydrological Verification

**Research checkpoint:** 10 December 2026

**Engineering investigation:** Rheal Thomas

**Status: Preliminary Engineering Assessment - Design Verification Pending**

## 1. Catchment characterization

| Parameter | Result |
|---|---:|
| Catchment area | 13.1076 km2 |
| DEM resolution | 30 m |
| Catchment cells | 14,564 |
| Catchment perimeter | 20.82 km |
| Minimum elevation | 52.24 m |
| Maximum elevation | 653.63 m |
| Mean terrain slope | 39.54% |
| Longest drainage path | 7.328 km |
| Reference Curve Number | 81.007 |
| Reference basin lag | 37.387 min |

The catchment was developed using QGIS, GRASS GIS,
Copernicus elevation data, ESA WorldCover and
HYSOGs250m hydrological soil classifications.

## 2. Historical rainfall analysis

NASA GPM IMERG V07 half-hourly precipitation data
were processed using three catchment-weighted cells.

| Rainfall cell | Weight |
|---|---:|
| A | 77.1285% |
| B | 18.9302% |
| C | 3.9412% |

| Year | Annual rainfall (mm) |
|---|---:|
| 2020 | 1368.104 |
| 2021 | 2013.099 |
| 2022 | 2209.926 |
| 2023 | 1501.271 |
| 2024 | 1481.996 |

### Data verification

- Five complete years verified.
- 263,088 source rainfall records.
- 87,696 weighted half-hourly intervals.
- 35 annual rainfall maxima calculated.
- Seven rainfall durations investigated.
- Historical years 2001-2019 remain outstanding.
- Independent ground-gauge validation remains outstanding.

## 3. Python rainfall-runoff modelling

The model uses cumulative SCS Curve Number rainfall
losses with initial abstraction equal to 20% of
potential maximum retention.

A mass-normalized triangular unit hydrograph was
implemented to transform effective rainfall into
direct runoff.

| Scenario | Curve Number | Lag (min) |
|---|---:|---:|
| Lower | 78.127 | 40.879 |
| Reference | 81.007 | 37.387 |
| Upper | 85.378 | 32.289 |

### Historical storm sensitivity results

| Duration | Rainfall (mm) | Lower peak (m3/s) | Reference peak (m3/s) | Upper peak (m3/s) |
|---|---:|---:|---:|---:|
| 60 min | 41.216 | 23.814 | 32.647 | 50.655 |
| 360 min | 84.660 | 65.524 | 75.409 | 91.267 |
| 1440 min | 121.913 | 51.312 | 62.955 | 83.464 |

All nine Python simulations passed numerical
mass-balance checks.

## 4. HEC-HMS implementation

HEC-HMS version 4.14 was configured using its
graphical interface, PowerShell and embedded Jython API.

| Component | Configuration |
|---|---|
| Basin | Maraval_Basin |
| Subbasin | Maraval_Upstream |
| Outlet | Bridge_Crossing |
| Loss method | SCS Curve Number |
| Transform | Standard SCS Unit Hydrograph |
| Curve Number | 81.007 |
| Initial abstraction | 11.910 mm |
| Lag | 37.387 min |
| Separate impervious area | 0% |
| Baseflow | None |
| Meteorologic model | Historical_Storm_2023 |
| Precipitation gage | Maraval_IMERG_2023 |
| Rainfall method | Specified Hyetograph |
| Simulation | Maraval_2023_Reference |
| Time interval | 5 minutes |

The historical storm occurred on 27 June 2023.

Rainfall window: 15:00-21:00 UTC.

Simulation window: 15:00-23:30 UTC.

The original 30-minute satellite rainfall was
uniformly subdivided into five-minute increments.

## 5. HEC-DSS rainfall verification

| Verification | Result |
|---|---:|
| Rainfall records | 103 |
| Original rainfall (mm) | 84.660425195 |
| Stored rainfall (mm) | 84.660425574 |
| Maximum individual error (mm) | 0.000000054306 |
| Timestamp verification | PASS |
| DSS readback | PASS |
| Simulation result records | 17 |
| Bridge flow records | 3 |

## 6. Python versus HEC-HMS comparison

| Parameter | Python | HEC-HMS |
|---|---:|---:|
| Peak discharge (m3/s) | 75.408523 | 73.770797 |
| Runoff volume (m3) | 524356.273232 | 524317.230494 |
| Runoff depth (mm) | 40.003988 | 40.001009 |
| Peak timestamp UTC | 18:25 | 18:20 |
| Time step (minutes) | 5 | 5 |

### Relative differences

- Peak discharge difference: -2.171805%.
- Runoff volume difference: -0.007446%.
- Reported peak timestamps differ by five minutes.
- Final HEC-HMS discharge: 0.037230 m3/s.

Python discharge represents interval-average values.
HEC-HMS discharge represents instantaneous values.

The peak and timing comparison must therefore
account for different sampling conventions.

## 7. Water balance

| Component | Result |
|---|---:|
| Total precipitation | 84.660425 mm |
| Effective precipitation | 40.003639 mm |
| Rainfall losses | 44.656787 mm |
| Integrated bridge runoff | 524317.230 m3 |

Cumulative effective rainfall and rainfall losses
reconcile with the stored precipitation depth.

Trapezoidal integration of the instantaneous bridge
hydrograph agrees with the HEC-DSS cumulative
flow record.

## 8. Engineering interpretation

The two computational approaches demonstrate close
agreement for the selected historical storm.

This supports numerical consistency of the
rainfall-loss methodology, unit conversions,
runoff transformation and catchment response.

The result does not constitute independent field
validation because both models share rainfall and
catchment assumptions.

Differences in hydrograph shape, sampling convention,
parameter rounding and recession duration have not
been separately quantified.

## 9. Research progress

- [x] GIS terrain preparation
- [x] Catchment delineation
- [x] Drainage network analysis
- [x] Outlet sensitivity assessment
- [x] Land-cover classification
- [x] Hydrological soil assessment
- [x] Curve Number estimation
- [x] Basin response time estimation
- [x] Five-year historical rainfall assessment
- [x] Nine Python flood simulations
- [x] HEC-HMS basin configuration
- [x] PowerShell and Jython automation
- [x] HEC-DSS rainfall verification
- [x] First HEC-HMS historical simulation
- [x] Bridge hydrograph extraction
- [x] Numerical model comparison
- [ ] Full comparative hydrograph plots
- [ ] Additional HEC-HMS sensitivity simulations
- [ ] Long-term rainfall frequency assessment
- [ ] Ground-gauge calibration
- [ ] Design flood selection
- [ ] HEC-RAS hydraulic modelling
- [ ] Bridge opening and freeboard assessment
- [ ] Scour and foundation investigation
- [ ] Structural design

## 10. Limitations

Historical maximum rainfall windows are not
necessarily complete or independent storms.

Fresh initial abstraction is assumed for each
window. Baseflow, antecedent moisture adjustment
and channel routing are excluded.

No flood return period or approved design discharge
has been established.

The reported discharge must not be used directly
as an adopted construction design flood.

## 11. Data governance

This public repository contains selected engineering
maps, aggregate results and technical documentation.

Raw rainfall datasets, private GIS data, HEC-HMS
project files, DSS databases and new computational
scripts remain in the local private project folder.

## 12. Data and software attribution

- NASA GPM IMERG V07
- USACE HEC-HMS 4.14
- HEC-DSS
- QGIS and GRASS GIS
- Copernicus GLO-30
- ESA WorldCover 2021
- HYSOGs250m
- NRCS SCS methodology
- Python
- PowerShell

Results are based on project computational logs
dated 10 December 2026.


## 13. Matched-Interval Hydrograph Verification

The historical six-hour storm of 27 June 2023
was used to compare the Python triangular unit
hydrograph with the standard HEC-HMS SCS unit
hydrograph.

Instantaneous HEC-HMS discharge samples were
converted to estimated five-minute interval means
using adjacent endpoint averages, consistent with
piecewise-linear trapezoidal integration.

The comparison includes 102 common intervals,
from 15:00 to 23:30 UTC.

| Metric | Result |
|---|---:|
| Python integrated runoff volume (m3) | 524356.273232 |
| HEC-HMS integrated runoff volume (m3) | 524317.230494 |
| Python interval-average peak (m3/s) | 75.408523 |
| HEC-HMS interval-average peak (m3/s) | 73.630917 |
| RMSE (m3/s) | 1.037935 |
| MAE (m3/s) | 0.705040 |
| Mean signed difference (m3/s) | -0.001276 |
| Maximum absolute difference (m3/s) | 2.290564 |

The mean signed difference is calculated as
HEC-HMS minus Python.

The low runoff volume discrepancy and comparatively
small discharge residuals support numerical consistency
for this shared-input historical simulation.

The final HEC-HMS discharge was 0.037230 m3/s,
indicating a small remaining recession tail.

No statistical confidence interval, independently
calibrated discharge or approved design flood has
been established.

### Historical storm figures

[Figures 14-18](Historical_Storm_Figures/README.md)

**Engineering status:** Preliminary Engineering
Assessment - Design Verification Pending.

