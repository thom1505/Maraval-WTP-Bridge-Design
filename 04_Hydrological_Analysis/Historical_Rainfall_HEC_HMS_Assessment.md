# Maraval WTP Bridge — Historical Rainfall and Hydrological Verification

**Engineering investigation:** Rheal Thomas  
**Study area:** Maraval, Trinidad and Tobago  
**Research checkpoint:** 11 December 2026  
**Status:** Preliminary Engineering Assessment — Design Verification Pending

## 1. Catchment and modelling basis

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

See the [GIS assessment](../03_GIS_Mapping/Preliminary_GIS_Results.md) and [hydrological atlas](../03_GIS_Mapping/Hydrological_Atlas/README.md) for detailed spatial methods, outlet screening, CN lookup assumptions and empirical response-time calculations.

## 2. Historical rainfall processing

NASA GPM IMERG V07 precipitation rates at half-hourly resolution were integrated to rainfall depths and weighted by the retained catchment area. Cell A contributes 77.1285%, B 18.9302%, C 3.9412%. Five complete years were verified, yielding 263,088 raw records, 87,696 synchronized weighted intervals and 35 annual maxima over durations 30, 60, 120, 180, 360, 720 and 1440 minutes. Years 2001–2019 remain outstanding.

| Year | Annual weighted rainfall (mm) |
|---|---:|
| 2020 | 1368.104 |
| 2021 | 2013.099 |
| 2022 | 2209.926 |
| 2023 | 1501.271 |
| 2024 | 1481.996 |

The annual maxima are computed within UTC calendar years and are descriptive, not frequency estimates.

## 3. Python rainfall-runoff methodology

Cumulative SCS CN losses use S = 25400/CN - 254 (mm), initial abstraction Ia = 0.2S, and cumulative direct runoff Q = (P-Ia)^2/(P-Ia+S) when P exceeds Ia, otherwise zero. Incremental excess is transformed through a mass-normalized triangular unit hydrograph. Original half-hour rainfall is distributed uniformly over five-minute intervals, with a 2.5-minute numerical sensitivity run. Python flow samples are interval means.

| Parameter | Lower | Reference | Upper |
|---|---:|---:|---:|
| Composite Curve Number | 78.127 | 81.007 | 85.378 |
| Initial abstraction (mm) | 14.222 | 11.910 | 8.700 |
| Basin lag (min) | 40.879 | 37.387 | 32.289 |

| Duration | Event start (UTC) | Rainfall (mm) | Lower peak | Reference peak | Upper peak |
|---|---|---:|---:|---:|---:|
| 60 min | 2022-10-05 14:30 | 41.216 | 23.814 | 32.647 | 50.655 |
| 360 min | 2023-06-27 15:00 | 84.660 | 65.524 | 75.409 | 91.267 |
| 1440 min | 2022-10-05 12:30 | 121.913 | 51.312 | 62.955 | 83.464 |

Peak units are m³/s. All nine runs passed numerical mass balance. The reference six-hour peak was 75.408523 m³/s at five-minute resolution and 76.005752 m³/s at 2.5-minute resolution. Temporal subdivision does not recover sub-half-hour rainfall variability.

## 4. HEC-HMS model implementation (six-hour baseline)

| Component | Setting |
|---|---|
| Software | HEC-HMS 4.14, GUI and Jython/PowerShell automation |
| Original / sensitivity project | Maraval_WTP_Bridge / Maraval_Phase10_Sensitivity |
| Basins | Maraval_Basin_Lower, Maraval_Basin, Maraval_Basin_Upper |
| Subbasin / sink | Maraval_Upstream / Bridge_Crossing |
| Meteorologic model / gage | Historical_Storm_2023 / Maraval_IMERG_2023 |
| Precipitation | Specified hyetograph |
| Control | Storm_2023_Control |
| Runs | Maraval_2023_Lower, Maraval_2023_Reference, Maraval_2023_Upper |
| Loss / transform | SCS Curve Number / standard SCS unit hydrograph (PRF 484) |
| Separate impervious / baseflow | 0% / none |
| Rainfall window | 27 June 2023, 15:00–21:00 source UTC rainfall labels |
| Simulation window | 15:00–23:30 source-aligned clock labels, 5-minute interval |

The upstream subbasin connects directly to the sink without an intervening routing reach. Parameter values are as shown in section 3, rounded to three decimals for HEC-HMS. The reference results were extracted from the original verified run; the lower and upper runs from the separate sensitivity project.

## 5. HEC-DSS input and output verification

| Check | Result |
|---|---|
| Rainfall timestamps | 103, initial zero plus 102 increments (72 rainfall intervals, 30 padded zeros) |
| Original / stored precipitation (mm) | 84.660425195 / 84.660425574 |
| Maximum individual rainfall readback error (mm) | 0.000000054306 |
| Reference exported DSS paths | 17, including 3 bridge flow paths |
| Timestamp / DSS readback | Passed |
| Valid instantaneous flow samples per scenario | 103 |
| Integrated discharge versus cumulative DSS record | Passed, tolerance 1 m³ |
| Rainfall excess plus losses versus stored input | Passed, tolerance 0.001 mm |

## 6. Historical six-hour HEC-HMS results and water balance

| Metric | Lower | Reference | Upper |
|---|---:|---:|---:|
| Instantaneous HEC-HMS peak (m³/s) | 63.851070 | 73.770797 | 89.793440 |
| Instantaneous peak clock label (absolute timezone unconfirmed) | 18:25 | 18:20 | 18:15 |
| Integrated HEC-HMS runoff (m³) | 459,371.35 | 524,317.23 | 633,094.79 |
| Effective rainfall (mm) | 35.051700 | 40.003639 | 48.300186 |
| Rainfall losses (mm) | 49.608725 | 44.656787 | 36.360239 |
| Runoff coefficient (%) | 41.396 | 47.249 | 57.051 |
| Final discharge (m³/s) | 0.060496 | 0.037230 | 0.010836 |

Rainfall excess plus losses reconciles with 84.660425574 mm in each case. Runoff coefficients are integrated outflow divided by total precipitation volume. Final discharge remains slightly positive; the recession window does not capture every possible tail contribution.

![HEC-HMS sensitivity hydrographs](Historical_Storm_Figures/19_Maraval_HECHMS_Sensitivity_Hydrographs.png)

## 7. Matched-interval comparison

The original reference comparison used instantaneous HEC-HMS and interval-mean Python peaks (difference -2.171805%). For the consistent three-scenario comparison, instantaneous HEC-HMS samples are converted to estimated interval means by adjacent endpoint averaging, equivalent to piecewise-linear trapezoidal integration. 102 common five-minute intervals are compared. RMSE is the root mean square residual; MAE is the mean absolute residual; signed residual is HEC-HMS minus Python. Relative differences use Python as denominator.

| Matched-interval metric | Lower | Reference | Upper |
|---|---:|---:|---:|
| Common intervals | 102 | 102 | 102 |
| Python peak mean (m³/s) | 65.523534 | 75.408523 | 91.266680 |
| HEC-HMS estimated peak mean (m³/s) | 63.803082 | 73.630917 | 89.531844 |
| Peak difference (%) | -2.625701 | -2.357302 | -1.900842 |
| Peak interval-end clock label, both models | 18:30 | 18:25 | 18:15 |
| RMSE (m³/s) | 0.967179 | 1.037935 | 1.179072 |
| MAE (m³/s) | 0.660042 | 0.705040 | 0.761935 |
| Maximum absolute residual (m³/s) | 2.141382 | 2.290564 | 3.611450 |
| Mean signed residual (m³/s) | -0.002247 | -0.001276 | -0.000229 |
| Python integrated volume (m³) | 459,440.10 | 524,356.27 | 633,101.79 |
| Relative volume difference (%) | -0.014965 | -0.007446 | -0.001107 |

The Python volume over the common window equals the reported full Python volume for these cases. All three peak interval endpoints agree. This agreement supports computational consistency under shared model assumptions, not field validation or independent estimates of uncertainty.

![Matched-interval peak comparison](Historical_Storm_Figures/20_Maraval_Cross_Model_Peaks.png)

## 8. Engineering interpretation (six-hour baseline)

The coupled upper scenario increases the instantaneous peak by about 40.6%, the integrated volume by 37.8%, and shifts the peak ten minutes earlier relative to the lower scenario. The peak range is conditional on the tested six-hour event and parameter assumptions. It must not be interpreted as a design discharge range or confidence interval. Larger total rainfall does not necessarily imply larger peak discharge; temporal distribution and catchment response also matter. Subsequent work should isolate parameter effects and investigate observed rainfall and streamflow, and design-frequency rainfall.

## 9. Nine-scenario verification and recession convergence

The six-hour baseline was extended to one-hour and 24-hour rainfall windows using separate working project copies, verified rainfall DSS records, identical basin parameter sets and five-minute simulation intervals. The new controls were prepared using UTC metadata; absolute clock interpretation remains subject to confirmation. The 1-hour DSS contained 43 samples (42 increments), and the 24-hour DSS contained 319 samples (318 increments). Both passed independent timestamp, unit and rainfall checks; the latter spans two daily records. The initial cumulative discharge value was unavailable and retained as missing, not fabricated. Instantaneous discharge remained complete. Rainfall partitioning, SCS excess and integrated versus stored cumulative flow passed.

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

The six-hour window produces the largest peak in all three coupled scenarios in both implementations. Matched peak differences range from -2.626% to +6.448%; RMSE ranges from 0.642 to 1.829 m³/s. Absolute matched-window volume differences do not exceed 0.5375%. Matched peak endpoints agree within five minutes. This is shared-input computational consistency, not independent calibration or a quantified prediction uncertainty.

For the one-hour cases, zero-rainfall recession was extended from 150 to 330 minutes (43 to 79 instantaneous samples). All original discharge samples were unchanged; final discharge is zero in all three cases. The recovered volumes reconcile with effective rainfall volume to numerical precision. Extended volume results are separate from original matched-window comparisons.

| Scenario | Original volume (m³) | Extended volume (m³) | Recovered volume (m³) | Extended vs Python full (%) | Final flow (m³/s) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Lower | 96,832.53 | 97,358.00 | 525.47 | +0.002260 | 0.000 |
| Reference | 126,381.60 | 126,689.72 | 308.12 | -0.000591 | 0.000 |
| Upper | 182,258.97 | 182,312.12 | 53.14 | -0.000541 | 0.000 |

The 60-minute and 1440-minute windows overlap on 5 October 2022 and are not independent events. The 360-minute window is from 27 June 2023. Comparisons use source-aligned elapsed time: the earlier six-hour HMS control retained Trinidad local-time metadata while the input clock labels were taken from UTC rainfall. Absolute physical timestamps require confirmation before field comparison. Original five-minute common windows are retained; the original six-hour and 24-hour Phase 11 recession windows were not extended in that phase. Phase 12 subsequently extended the six-hour reference and individual sensitivity cases; all 81 Python factorial cases use the longer recession. No design discharge or return period is adopted.

![Maraval Nine Scenario Peaks](Historical_Storm_Figures/24_Maraval_Nine_Scenario_Peaks.png)

![Maraval Historical Hydrograph Response](Historical_Storm_Figures/25_Maraval_Historical_Hydrograph_Response.png)

![Maraval Matched Runoff Volumes](Historical_Storm_Figures/26_Maraval_Matched_Runoff_Volumes.png)

![Maraval Cross Model Error](Historical_Storm_Figures/27_Maraval_Cross_Model_Error.png)

![Maraval Recession Convergence](Historical_Storm_Figures/28_Maraval_Recession_Convergence.png)

### Phase 12 — Individual sensitivity, interactions and historical scenario envelopes

The six-hour 27 June 2023 window (84.660425 mm) was used for seven one-factor-at-a-time simulations in Python and HEC-HMS. A separate 27-combination Python factorial experiment was then extended to all three historical rainfall windows (81 combinations in total, including the 27 six-hour combinations). The same 13.1076 km² area, loss and transform assumptions apply. Each window uses a 330-minute zero-rainfall recession, with five-minute computation and a 2.5-minute Python refinement test. The rounded parameters below differ slightly from the original Phase 9A exact parameter values. CN and initial abstraction are deliberately independent here, rather than imposing Ia = 0.2S.

| Parameter | Low | Reference | High |
|---|---:|---:|---:|
| CN | 78.127 | 81.007 | 85.378 |
| Ia (mm) | 8.700 | 11.910 | 14.222 |
| Lag (min) | 32.289 | 37.387 | 40.879 |

| Six-hour case | Python mean peak (m³/s) | HMS estimated mean peak (m³/s) | HMS full runoff (m³) | HMS vs Python peak (%) |
|---|---:|---:|---:|---:|
| Reference | 75.408 | 73.631 | 524,351.69 | -2.356 |
| CN low | 69.356 | 67.787 | 482,222.92 | -2.262 |
| CN high | 85.640 | 83.466 | 596,757.29 | -2.538 |
| Ia low | 78.418 | 76.661 | 558,104.02 | -2.240 |
| Ia high | 73.051 | 71.300 | 500,296.26 | -2.397 |
| Lag short | 77.644 | 76.358 | 524,351.69 | -1.656 |
| Lag long | 73.808 | 71.730 | 524,351.69 | -2.815 |

The seven comparisons cover 966 scenario-interval pairs. Maximum absolute peak difference is 2.8154%; maximum relative full-volume difference is approximately 7.843e-7 percent (less than 0.005 m³ absolute). All seven HEC-HMS runs end at zero flow. The six-hour reference rerun using UTC control metadata and longer recession reproduced all original discharge samples exactly. The original Phase 11 common-window metrics remain unchanged; absolute field timing is not independently verified. The one-factor peak ranges relative to each model's reference are CN 21.595% / 21.294%, Ia 7.117% / 7.281%, and lag 5.088% / 6.286% (Python / HMS). Lag conserves full runoff volume.

| Rainfall window | Rainfall (mm) | Minimum peak | Reference peak | Maximum peak | Full runoff volume range (m³) | Peak timing range (min) |
|---|---:|---:|---:|---:|---:|---:|
| 1 h | 41.216 | 23.814 | 32.646 | 50.654 | 97,358–182,312 | 80–95 |
| 6 h | 84.660 | 65.524 | 75.408 | 91.266 | 459,444–633,100 | 195–210 |
| 24 h | 121.913 | 51.313 | 62.954 | 83.463 | 850,174–1,072,035 | 195–210 |

Peaks are Python five-minute interval means (m³/s); timing is elapsed from the window start. The six-hour window produces the largest peak among the three tested windows, not a proven critical design duration. Minimum peaks occur at CN low / Ia high / lag long; maximum peaks at CN high / Ia low / lag short. Volume is independent of lag to numerical precision. The 81 cases include 15,390 scenario-interval pairs (27 × (78 + 138 + 354)); they are deterministic parameter combinations, not independent storm observations. Maximum absolute mass balance residual is 2.33e-10 m³; maximum absolute fine-step peak differences for 1, 6 and 24 hours are 3.172%, 0.993% and 2.007% respectively. Uniform subdivision adds no rainfall information.

| Factorial share of peak variation | 1 h | 6 h | 24 h |
|---|---:|---:|---:|
| CN | 50.026% | 85.897% | 69.643% |
| Ia | 34.864% | 9.143% | 15.394% |
| Lag | 14.444% | 4.921% | 14.770% |
| Interactions combined | 0.666% | 0.039% | 0.193% |

| Conditional peak range (m³/s), min–max | 1 h | 6 h | 24 h |
|---|---:|---:|---:|
| CN | 9.159–13.334 | 15.915–16.893 | 15.138–18.007 |
| Ia | 7.885–11.224 | 5.086–5.685 | 7.157–8.525 |
| Lag | 4.682–7.638 | 3.448–4.488 | 6.587–8.814 |

CN has the largest arithmetic peak-variation share in each window; short-window conditional CN and Ia ranges overlap, so uniform conditional dominance is not established for that window. Six-hour runoff volume variation is 79.701% CN, 20.242% Ia and 0.057% CN–Ia interaction; lag accounts for 80.929% of six-hour peak timing variation. These are equal-grid deterministic variance shares, not statistical probabilities, significance tests or confidence limits. Field priorities include soil/land-cover verification, antecedent conditions and timing observations. Physical joint plausibility of parameter combinations remains unverified. Pointwise envelope boundaries do not necessarily represent a single realizable hydrograph. The two October 2022 windows overlap. No measured flow calibration, baseflow, channel routing, rainfall frequency, adopted design discharge or hydraulic capacity has been established. The factorial runs are Python only; the seven six-hour individual cases have HEC-HMS cross-checks, not all 81 cases.

![Individual parameter sensitivity](Historical_Storm_Figures/29_Maraval_Individual_Parameter_Sensitivity.png)

![Historical scenario envelopes](Historical_Storm_Figures/30_Maraval_Historical_Scenario_Envelopes.png)

![Pointwise hydrograph envelopes](Historical_Storm_Figures/31_Maraval_Hydrograph_Envelopes.png)

![Factorial contributions](Historical_Storm_Figures/32_Maraval_Factorial_Contributions.png)

![Conditional sensitivity ranges](Historical_Storm_Figures/33_Maraval_Conditional_Sensitivity.png)

## 10. Research progress and next steps

| Workstream | Status |
|---|---|
| GIS, drainage, outlet sensitivity, land cover, soils and CN | Preliminary computational work complete |
| Historical rainfall 2020–2024 | Five years processed; gauge comparison pending |
| Python historical modelling | 9 of 9 planned simulations computed |
| HEC-HMS historical modelling | 9 of 9 planned simulations computed; three additional recession reruns passed |
| Matched hydrograph verification | All nine scenarios checked; 1,386 scenario-interval pairs |
| Individual CN, abstraction and lag sensitivity | Seven paired runs verified; 81 Python factorial combinations across three windows |
| Long-term rainfall / frequency analysis | Pending; 2001–2019 not yet processed |
| Survey, measured flow calibration, design criteria and adopted discharge | Pending |
| HEC-RAS, opening, afflux, freeboard, scour and geotechnical analysis | Pending |
| Structural design, drawings, quantities and independent review | Pending |

## 11. Limitations and data governance

The 30 m surface model is not a surveyed channel or bare-earth model. Vertical datum, outlet location and channel geometry require field verification. WorldCover 2021 may not reflect recent development; built-up land is not directly connected impervious area. Resampling the approximately 250 m soil product to a 10 m grid adds no new soil information. The satellite rainfall series requires ground-gauge assessment; five years of annual maxima are not sufficient to establish a defensible design-frequency analysis alone. Historical windows can overlap and are not necessarily complete storms. Each event starts with fresh initial abstraction; antecedent moisture adjustment, baseflow and explicit channel routing are excluded. Lower, reference and upper cases are coupled parameter scenarios, not statistical confidence bounds. Shared-input computational agreement is not independent calibration. No return-period flood, approved design discharge, hydraulic capacity, freeboard, scour depth, foundation or structural adequacy has been established.

Public documentation contains selected maps, aggregate results and figures. Raw rainfall, private GIS, HEC-HMS project and DSS files, and new computational scripts remain local. No new private source material is included in this publication.

## 12. Supporting figures and evidence

[Historical rainfall and flood modelling gallery — Figures 10–33](Historical_Storm_Figures/README.md).

Evidence: reported Phase 8F/9A rainfall and Python simulation results, Phase 9C DSS readback, Phase 9H/9K reference comparison, Phase 10E sensitivity extraction and Phase 10F matched-interval checks, Phase 11C–11G DSS audits, pilot recovery, batch computations, recession convergence and independent metric recalculation, dated 10–11 December 2026. Phase 12A–12E reported controlled sensitivity, factorial envelope and figure verification outputs, 11 December 2026. Data and software attribution: NASA GPM IMERG V07, USACE HEC-HMS 4.14 and HEC-DSS, QGIS, GRASS GIS, Copernicus GLO-30, ESA WorldCover 2021, HYSOGs250m, NRCS SCS methodology, Python and PowerShell. This write-up is based on the reported outputs, not an independent rerun of private model data.
