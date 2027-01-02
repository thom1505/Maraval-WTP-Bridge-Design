# Maraval WTP Access Bridge

**Preliminary engineering study · Maraval, Trinidad and Tobago**

The study examines a proposed access bridge to the Maraval Water Treatment
Plant. It brings together catchment and rainfall analysis, exploratory flood
modelling, hydraulic screening and structural load assessment. The aim is to
identify the evidence needed to select and verify a crossing that can support
reliable plant access during flooding.

**Current research update** — [R63 native energy audit](research/R63-native-audit/index.html) · [Editable R63 manuscript](research/R63-native-audit/Maraval-R63-Journal-Draft.docx) · [R63 methods and data](research/R63-native-audit/README.md)

R63 maps local and cumulative energy residuals in two schematic profiles. Its loss assumptions and station-length proxies limit interpretation.

**R62 research** — [R62 manuscript and experiments](research/R62/index.html) · [Methods and data](research/R62/README.md) · [Editable manuscript](research/R62/Maraval-Hydraulic-Threshold-Extended-IEEE.docx) · [Interactive landing page](https://thom1505.github.io/Maraval-WTP-Bridge-Design/#latest-research)

R62 adds an analytical grid-resolution audit and a synthetic trapezoidal-opening experiment with three random seeds. The results remain idealised and do not establish site-specific bridge adequacy.

**Survey checkpoint** — [R55 drawing and satellite comparison](research/R55/README.md) · [Interactive comparison](https://thom1505.github.io/Maraval-WTP-Bridge-Design/#r55-reconciliation)

The original PDF contains 25 printed levels. Four overlapping or obscured
readings are now legible and await point identification. The 21 earlier
label positions sample seven satellite cells under the R37 placement.
A single height adjustment leaves a worst discrepancy of at least 9.43 m
across those pairs. No correction has been applied. The [survey records
request](research/R55/field_request.md) identifies Field Book 148 and the
benchmark records needed to proceed.

[R54 satellite profiles](research/R54/README.md) · [Four-page atlas](research/R54/Maraval_R54_Satellite_Profiles.pdf) · [Interactive profiles](https://thom1505.github.io/Maraval-WTP-Bridge-Design/#r54-profiles)

Follow the 600 m river corridor and 235.7 m access road, then compare five
240 m transects. The central 20 m of the crossing transect spans only two
Copernicus GLO-30 cells. Resolve bed, road and bridge elevations by survey
before assessing clearance. All geometry remains preliminary.

[Read the R53 paper](research/R53/Manuscript_R53.md) or
[reproduce the PyCaret study](research/R53/README.md). The numerical
experiments use simulated flows and hypothetical sections. The satellite
profiles supply map context only.

## Progress to date

| Revision | Work completed | Current limit |
| --- | --- | --- |
| [R04](revisions/R04/README.md) | Established trial crossing geometry and initial hydraulic and structural assumptions. | Geometry and freeboard are unverified. |
| [R05](revisions/R05/README.md) | Produced 36 exploratory rainfall-runoff hydrographs. | Hypothetical storms and uncalibrated response; no return periods assigned. |
| [R06](revisions/R06/README.md) | Ran 144 idealised rectangular-channel sensitivity cases. | Uniform-flow estimates do not establish bridge water levels. |
| [R07](revisions/R07/README.md) | Ran 432 idealised contraction-energy cases and prepared survey and bridge-geometry templates. | Surveyed HEC-RAS modelling remains outstanding. |
| [R08](revisions/R08/README.md) | Calculated whole-bridge dead-load effects and unit-load influence lines. | No girder capacity or traffic checks at this stage. |
| [R09](revisions/R09/README.md) | Screened one-lane HL-93 truck, tandem and lane loading for four assumed spans. | Whole-bridge effects; transverse distribution and full combinations unverified. |
| [R10](revisions/R10/README.md) | Screened trial girder stresses, factored demands and conditional flexural resistance across 12 cases. | Shear resistance, strand design, losses and full code compliance remain unverified. |
| [R11](revisions/R11/README.md) | Screened signed shear demand at three trial offsets across 36 cases. | Critical sections, patterned loading, distribution and shear resistance remain unverified. |
| [R12](revisions/R12/README.md) | Tested 216 conditional vertical-stirrup demand scenarios. | Effective shear depth, angle, concrete contribution and detailing are unverified. |
| [R13](revisions/R13/README.md) | Calculated 24 immediate elastic deflection and camber cases. | Long-term movement, actual stiffness, lane distribution and serviceability criteria remain unverified. |
| [R14](revisions/R14/README.md) | Screened 36 assumed creep and prestress-loss scenarios. | No calibrated time-dependent model or measured loss data. |
| [R15](revisions/R15/README.md) | Derived strength-based concrete moduli and ran 12 compression-only screens and 36 revised response cases. | Strength selection, tension, durability and full code compliance remain unverified. |

The desktop catchment delineation reports **13.1076 km²** and a **7.33 km**
longest flow path. These values depend on terrain data and outlet selection.
Earlier rainfall and GIS research is retained in the detailed record below.

## Trial dimensions

These are modelling inputs, not surveyed or approved dimensions. Clear
hydraulic opening and bearing-to-bearing span must be established separately.

| Element | Trial value | Status |
| --- | --- | --- |
| Hydraulic opening | 20 m; alternatives 15, 25 and 30 m | R04–R07 sensitivity values |
| Structural support span | 15, 20, 25 and 30 m | R08–R15 assumed spans |
| Overall deck width | 7.50 m | Trial layout |
| Prestressed girders | 5; 1.20 m deep | Trial layout |
| Structural deck slab | 0.20 m thick | Trial input |
| Additional surfacing | 0.075 m thick | Trial input |
| Freeboard | 1.0 m target | Water level and soffit not verified |
| Trial girder flanges | 0.75 m wide; top 0.20 m and bottom 0.25 m thick | Idealised R10 section |
| Trial girder web | 0.15 m thick | Idealised R10 section |
| Trial composite slab width | 1.50 m per girder | Assumed effective width, pending verification |

## Design codes and methods

| Code or reference | Use and status |
| --- | --- |
| [AASHTO LRFD Bridge Design Specifications, 10th edition (2024)](https://store.transportation.org/Item/PublicationDetail?ID=5377) | Proposed governing code. Section 2 covers design criteria, Section 3 loads and load factors, and Section 5 concrete structures. Local adoption, amendments and complete compliance remain unconfirmed. |
| AASHTO LRFD historical Article 5.4.2.4 | R15 uses the strength and unit-weight modulus equation documented in the [FHWA concrete primer](https://www.fhwa.dot.gov/bridge/concrete/hif19067_Nov2021.pdf#page=88). Verify the current edition before design. |
| AASHTO LRFD historical Article 5.9.4 | R15 uses compression limits from the [FHWA prestressed girder example](https://www.fhwa.dot.gov/bridge/lrfd/pscus056.cfm) for a limited midspan screen. Tension and all other code checks remain open. |
| AASHTO LRFD Sections 3 and 5 | R09 screens HL-93; R10–R12 use simplified load, flexure and shear calculations. [FHWA shear example](https://highways.dot.gov/media/62171#page=55) illustrates the stirrup relation. No full code implementation. |
| AASHTO LRFD historical Articles 2.5.2.6.2 and 3.6.1.3.2 | R13 uses the optional live-deflection comparison described in the [FHWA workshop manual](https://www.fhwa.dot.gov/resourcecenter/teams/structures-geotechnical-hydraulics/Structural_Design_UHPC_Workshop_Manual.pdf#page=138). Owner adoption and actual lanes remain unconfirmed. |
| [FHWA refined analysis manual](https://www.fhwa.dot.gov/bridge/pubs/hif18046.pdf) | Supporting explanation of HL-93 and dynamic allowance. |
| [FHWA Federal Lands structural guidance](https://flh.fhwa.dot.gov/resources/design/pddm/Chapter_10.pdf#page=60) | Background for R14 camber sensitivity. R14 does not implement the PCI multipliers or a time-step loss method. |
| NRCS Curve Number, Manning equation and specific energy | Exploratory runoff and hydraulic methods. Site calibration and surveyed sections are pending. |
| [USACE HEC-RAS](https://www.hec.usace.army.mil/software/hec-ras/) | Planned detailed hydraulic modelling after survey and boundary conditions are established. |

The Python calculations and editable inputs are in each revision folder.
See [R15 code](revisions/R15/concrete_strength_screen.py) and
[R15 assumptions](revisions/R15/README.md). Code-informed screening does
not constitute design approval.

## What the 20 m trial shows

| Quantity | Screening result | Interpretation |
| --- | ---: | --- |
| Whole-bridge permanent line load | 116.6875 kN/m | R08 assumed total |
| Whole-bridge dead-load midspan moment | 5,834 kN·m | Simply supported 20 m trial span |
| Whole-bridge peak HL-93 moment with impact | 2,101 kN·m | R09 one lane, before the separate presence multiplier |
| Trial girder transfer / effective prestress | 3,200 / 2,560 kN | Assumed, with 20% reduction |
| Trial girder Strength I midspan demand | 3,028 kN·m | R10 assumes 35% live-load share |
| Conditional flexural resistance | 4,102 kN·m | Assumed strand stress and resistance factor |
| Demand / conditional resistance | 0.738 | Illustrative ratio only; no code acceptance established |
| Factored support reaction | 635 kN | R10 support envelope; shear resistance not checked |
| Maximum factored shear at 1 m from bearing centreline | 583 kN | R11 trial section, 35% assumed live share; full-span lane loading |
| Conditional Av/s at 45° with no concrete or prestress contribution | 1,714 mm²/m | R12 assumes phi 0.90, fy 420 MPa and dv 900 mm; no detailing check |
| Immediate permanent net midspan movement | -5.18 mm | R13, 32 GPa service modulus; negative is upward |
| Live-load midspan deflection proxy | 4.36 mm | R13, 32 GPa and two trial lanes; illustrative L/800 is 25 mm |
| Strength-based girder modulus | 35.87 GPa | R15, 45 MPa and 24 kN/m³ trial concrete |
| Compression-only strength indicators | 20.24 MPa transfer / 12.22 MPa service | R15, 35% live share; historical limits only |
| Revised live midspan proxy | 4.00 mm | R15, two trial lanes and strength-based moduli |
| Revised long-term permanent movement proxy | -16.05 mm | R15, 20% assumed loss and middle creep scenario |

R10 also varies the assumed live-load share from 25% to 45%. These shares
are sensitivity inputs, not code-based distribution factors. The 20 m
hydraulic opening and 20 m structural span are separate trial assumptions.
No approved design flood, freeboard, scour depth or foundation capacity
has been established.

## Next engineering steps

1. Confirm the governing standards and design vehicles with the owner and
   responsible bridge engineer.
2. Obtain surveyed cross-sections, alignment, vertical datum, deck and
   soffit levels, and geotechnical information. Calibrate hydrology with
   available local rainfall and flood records.
3. Build and review the HEC-RAS model, including tailwater, blockage,
   overtopping and scour assessment.
4. Select an actual girder and tendon layout. Verify load distribution,
   prestress losses, service stresses, flexure, shear, fatigue, deflection,
   bearings and foundations under applicable combinations.
5. Obtain independent professional review before design issue or construction.

Each revision folder contains its methods, inputs, outputs and limitations.
See [R15 strength-based results](revisions/R15/strength_based_sensitivity.csv),
[R15 compression checks](revisions/R15/compression_screen.csv),
[R14 loss and creep results](revisions/R14/long_term_sensitivity.csv),
[R13 deflection results](revisions/R13/deflection_screen_results.csv),
[R12 stirrup sensitivity](revisions/R12/stirrup_sensitivity.csv),
[R11 shear results](revisions/R11/shear_screen_results.csv),
[R10 results](revisions/R10/girder_screen_results.csv) and
[trial inputs](revisions/R10/trial_inputs.json) for the calculations.

---

## Detailed earlier project record

The material below retains the earlier research checkpoint and its original
dates and limitations. The revision tables above describe the current
checkpoint where earlier statements refer to work as planned.

# Maraval Water Treatment Plant — Bridge Engineering Design

### Integrated geospatial, hydrological, hydraulic and structural engineering assessment

**Engineering investigation:** Rheal Thomas  
**Study area:** Maraval, Trinidad and Tobago  
**Research checkpoint:** 14 December 2026  
**Status:** Preliminary Engineering Assessment — Design Verification Pending

## 1. Executive Summary and Project Purpose

### Project background

The proposed Maraval River bridge crossing is intended to provide reliable and resilient access to the Maraval Water Treatment Plant in Trinidad and Tobago. Given the steep upstream terrain and potential exposure to extreme rainfall and flooding, the crossing requires an integrated engineering assessment that considers catchment hydrology, river hydraulics, erosion, scour, foundation conditions and structural performance.

The objective of this investigation is to establish a scientifically defensible and technically sound basis for the preliminary and detailed engineering design of the proposed bridge, reducing uncertainty in design flood estimation and supporting the long-term safety, durability and operational reliability of critical water supply infrastructure.

### Proposed engineering approach

The investigation integrates geospatial analysis, satellite rainfall assessment, extreme-value statistics, computational hydrology, hydraulic modelling and conventional civil engineering design within a progressive verification framework.

Catchment characteristics are established through digital terrain analysis, drainage network delineation, land-cover classification and hydrological soil assessment. Historical rainfall is then evaluated to determine the magnitude, duration and frequency of extreme precipitation events. These findings will inform rainfall-runoff simulations, design flood hydrographs and hydraulic assessments of the proposed crossing.

The methodology combines Python-based computational analysis with established engineering software, including QGIS, GRASS GIS, Google Earth Engine, HEC-HMS and, in subsequent stages, HEC-RAS. Cross-model comparisons and systematic sensitivity assessments are used to evaluate numerical consistency and identify the parameters that most strongly influence predicted flood response.

### Research findings and progress

The investigation has delineated and computationally verified a contributing catchment of **13.1076 km²**, comprising 14,564 terrain cells at 30 m resolution.

The historical rainfall assessment has been extended to cover the complete 24-year period from 2001 to 2024 using NASA GPM IMERG V07 satellite precipitation data. A comprehensive quality assurance process successfully verified 1,262,304 source rainfall observations, producing 420,768 catchment-weighted half-hourly rainfall depths and 168 annual rainfall maxima across seven storm durations.

Independent spatial verification confirmed complete rainfall grid coverage of the delineated catchment. The estimated mean annual catchment rainfall is 1,636.40 mm, while the maximum historical 24-hour rainfall depth is 121.91 mm.

Extreme-value statistical analysis has subsequently generated 98 exploratory return-period rainfall estimates using Gumbel and Generalized Extreme Value (GEV) distributions. Statistical uncertainty was evaluated through 500 paired-year bootstrap replicates and 2,352 leave-one-year-out return-level estimates.

The results provisionally favour the Gumbel distribution as the reference candidate for preliminary rainfall frequency analysis because of its lower AICc across all seven durations, narrower bootstrap confidence intervals and reduced sensitivity to individual historical years. The GEV distribution is retained as an alternative model for assessing extrapolation uncertainty. The independently fitted 200-year GEV depths decrease between 12 and 24 hours, and all seven GEV duration fits attracted bootstrap stability review flags. No final model or design curve is adopted.

Earlier historical rainfall-runoff investigations also included nine Python and nine HEC-HMS simulations, cross-model comparisons, recession convergence testing and 81 factorial parameter sensitivity simulations. The largest tested historical HEC-HMS instantaneous peak was 89.793 m³/s, while the largest Python factorial interval-average peak was 91.266 m³/s. These values represent exploratory historical scenario responses rather than adopted design discharges. The earlier simulations retain their original five-year rainfall inputs and have not been rerun with the refined weights.

[View the complete long-term rainfall assessment](04_Hydrological_Analysis/Long_Term_Rainfall_Assessment_2026-12-14.md) (through annual maxima).

The preliminary IDF and DDF investigation is now computationally complete. All 49 Gumbel reference estimates satisfy the implemented point consistency checks. The alternative GEV curves retain one duration-consistency violation and greater bootstrap instability. Three new statistical rainfall figures document the results.

[View the rainfall frequency and uncertainty assessment](04_Hydrological_Analysis/Rainfall_Frequency_Assessment_2026-12-14.md)

### Proposed engineering deliverables

The remaining investigation will build upon the completed computational work to develop:

- Refinement and independent validation of the preliminary intensity-duration-frequency and depth-duration-frequency relationships.
- Design rainfall events and return-period flood hydrographs.
- Hydraulic modelling of the river and proposed bridge crossing.
- Assessment of bridge opening requirements, flood levels, afflux and freeboard.
- Erosion, scour and foundation assessments.
- Structural engineering design, drawings, quantities and construction recommendations.
- Independent technical verification and field validation.

### Engineering significance and current status

The principal value of the investigation is its integration of reproducible computational methods with established engineering practice. Rather than relying on a single rainfall event, empirical formula or unverified numerical model, the methodology evaluates multiple historical events, statistical distributions, parameter combinations and computational implementations.

The resulting framework is intended to support transparent engineering decisions, identify critical uncertainties and provide a documented technical basis for infrastructure resilience and flood-risk management.

The project remains at the preliminary engineering assessment stage. Local rainfall gauge comparison, topographic and channel surveys, measured-flow assessment, geotechnical investigation and independent engineering review are required before final design rainfall, discharge, hydraulic capacity or structural parameters can be adopted.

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

## 4. Earlier five-year historical rainfall and Python simulations

For the earlier historical simulations, NASA GPM IMERG V07 half-hourly rainfall was weighted over three cells (77.1285%, 18.9302%, 3.9412%). Annual totals for 2020–2024 are 1,368.104, 2,013.099, 2,209.926, 1,501.271 and 1,481.996 mm respectively. The Python implementation uses cumulative SCS CN losses (initial abstraction = 0.2 times potential maximum retention) and a mass-normalized triangular unit hydrograph. All nine historical runs passed numerical mass-balance checks. Peak values below are five-minute interval averages in m³/s.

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

The 60-minute and 1440-minute windows overlap on 5 October 2022 and are not independent events. The 360-minute window is from 27 June 2023. Comparisons use source-aligned elapsed time: the earlier six-hour HMS control retained Trinidad local-time metadata while the input clock labels were taken from UTC rainfall. Absolute physical timestamps require confirmation before field comparison. Original five-minute common windows are retained; the original six-hour and 24-hour Phase 11 recession windows were not extended in that phase. Phase 12 subsequently extended the six-hour reference and individual sensitivity cases; all 81 Python factorial cases use the longer recession. No design discharge or return period is adopted.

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

CN has the largest arithmetic peak-variation share in each window; short-window conditional CN and Ia ranges overlap, so uniform conditional dominance is not established for that window. Six-hour runoff volume variation is 79.701% CN, 20.242% Ia and 0.057% CN–Ia interaction; lag accounts for 80.929% of six-hour peak timing variation. These are equal-grid deterministic variance shares, not statistical probabilities, significance tests or confidence limits. Field priorities include soil/land-cover verification, antecedent conditions and timing observations. Physical joint plausibility of parameter combinations remains unverified. Pointwise envelope boundaries do not necessarily represent a single realizable hydrograph. The two October 2022 windows overlap. For these earlier historical simulations, measured flow calibration, baseflow and channel routing were not established or included; no adopted design discharge or hydraulic capacity has been established. The factorial runs are Python only; the seven six-hour individual cases have HEC-HMS cross-checks, not all 81 cases.

![Individual parameter sensitivity](04_Hydrological_Analysis/Historical_Storm_Figures/29_Maraval_Individual_Parameter_Sensitivity.png)

![Historical scenario envelopes](04_Hydrological_Analysis/Historical_Storm_Figures/30_Maraval_Historical_Scenario_Envelopes.png)

![Pointwise hydrograph envelopes](04_Hydrological_Analysis/Historical_Storm_Figures/31_Maraval_Hydrograph_Envelopes.png)

![Factorial contributions](04_Hydrological_Analysis/Historical_Storm_Figures/32_Maraval_Factorial_Contributions.png)

![Conditional sensitivity ranges](04_Hydrological_Analysis/Historical_Storm_Figures/33_Maraval_Conditional_Sensitivity.png)

## 7. Integrated engineering workflow

**Hydraulic readiness update (15 December 2026): Phase 12A inventory and site-map export completed; geometry and field verification outstanding.** [Hydraulic readiness checkpoint](04_Hydrological_Analysis/Hydraulic_Readiness_Checkpoint_2026-12-15.md). No native HEC-RAS simulations or design adoption.


**Current checkpoint (15 December 2026): Phase 11I.2 completed — exploratory computational hydrology, not approved for design.** See the [integrated preliminary hydrology checkpoint](04_Hydrological_Analysis/Integrated_Preliminary_Hydrology_Checkpoint_2026-12-15.md) and Figures 44–47. The [Phase 11F checkpoint](04_Hydrological_Analysis/Synthetic_Storm_Runoff_Checkpoint_2026-12-14.md) remains a historical record.

```mermaid
flowchart TD
    A[Terrain and catchment characterization] --> B[24-year weighted IMERG rainfall record]
    B --> C[Annual maxima and frequency fits to 168 hours]
    C --> D[500 paired-year bootstrap draws]
    C --> E[28224 point runoff scenarios]
    E --> F[Nested rainfall consistency sensitivity]
    F --> G[Bounded critical duration screening]
    G --> H[39 selected native HEC-HMS runs]
    D --> I[19500 conditional uncertainty simulations]
    H --> I
    I --> J[Integrated discharge register and 126 interval checks]
    J --> K[42 exploratory steady-flow sensitivity cases]
    K --> L[HEC-RAS geometry and boundary condition preparation]
    M[Survey and observed rainfall and discharge validation] --> L
    L --> N[Exploratory hydraulic sensitivity and scour]
    M --> O[Design criteria and independent engineering review]
    N --> O
    O --> P[Approved design and structural assessment]
    classDef complete fill:#e7f3e8,stroke:#428653,color:#153b20
    classDef next fill:#fff3cd,stroke:#d97706,color:#78350f
    classDef pending fill:#f1f5f9,stroke:#64748b,color:#334155
    class A,B,C,D,E,F,G,H,I,J,K complete
    class L next
    class M,N,O,P pending
```

The 100-year rainfall reference case gives a Python five-minute mean peak of 107.824 m³/s and a native HEC-HMS sampled endpoint peak of 108.694 m³/s. The all-draw projected conditional reference interval is 75.366–131.304 m³/s; upper-parameter 97.5th percentile is 146.911 m³/s. These are conditional exploratory estimates, not adopted flood discharges. No duration winner reaches the seven-day boundary within the tested point-estimate grid. All 18 distinct current-versus-prior native duration comparisons retain their rankings. Physical validation, moisture recovery assessment, gauge bias and engineering review remain outstanding. The next computational phase is hydraulic model readiness and geometry verification, not design adoption.

## 8. Engineering atlas and technical documentation

The atlas comprises 36 numbered figures, including the three preliminary rainfall frequency figures. Figures 01–09 cover spatial and hydrological characterization; Figures 10–33 cover rainfall and flood modelling. The earlier figures remain available as historical checkpoints.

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

### Historical hydrology — Figures 10–33

[View all 24 rainfall and flood modelling figures](04_Hydrological_Analysis/Historical_Storm_Figures/README.md)

| Technical report | Scope |
|---|---|
| [Preliminary GIS and Catchment Assessment](03_GIS_Mapping/Preliminary_GIS_Results.md) | Terrain, D8 drainage, catchment, morphometry and maps 01–03 |
| [Preliminary Hydrological Assessment](03_GIS_Mapping/Hydrological_Atlas/README.md) | Outlet screening, land cover, soil and CN lookup assumptions, hypothetical runoff and response-time calculations |
| [Historical Rainfall and HEC-HMS Assessment](04_Hydrological_Analysis/Historical_Rainfall_HEC_HMS_Assessment.md) | Rainfall processing, Python runs, HEC-HMS configuration, DSS verification, nine-scenario results, residual analysis and factorial parameter sensitivity |

### Rainfall frequency - Figures 34-36

![Preliminary Gumbel IDF curves](04_Hydrological_Analysis/Rainfall_Frequency_Figures/35_Maraval_Preliminary_IDF.png)

[View all three rainfall frequency figures and statistical results](04_Hydrological_Analysis/Rainfall_Frequency_Assessment_2026-12-14.md)

## 9. Development roadmap

**Status update:** Phase 11I.2 supersedes earlier computational roadmap milestones below. See Section 7 and the integrated checkpoint for the current status and next phase.

| Workstream | Status |
|---|---|
| GIS, drainage, outlet sensitivity, land cover, soils and CN | Preliminary computational work complete |
| Historical rainfall 2020–2024 | Five years processed; gauge comparison pending |
| Python historical modelling | 9 of 9 planned simulations computed |
| HEC-HMS historical modelling | 9 of 9 planned simulations computed; three additional recession reruns passed |
| Matched hydrograph verification | All nine scenarios checked; 1,386 scenario-interval pairs |
| Individual CN, abstraction and lag sensitivity | Seven paired runs verified; 81 Python factorial combinations across three windows |
| Long-term rainfall / frequency analysis | Preliminary IDF/DDF curves and uncertainty screening complete; gauge validation pending |
| Survey, measured flow calibration, design criteria and adopted discharge | Pending |
| HEC-RAS, opening, afflux, freeboard, scour and geotechnical analysis | Pending |
| Structural design, drawings, quantities and independent review | Pending |

## 10. Software, evidence and limitations

QGIS 3.44.16, GRASS GIS 8.5, GDAL 3.13.3, Python/PyQGIS, HEC-HMS 4.14, HEC-DSS and PowerShell/Jython support the completed computational work. HEC-RAS and structural software are planned for subsequent stages.

The 30 m surface model is not a surveyed channel or bare-earth model. Vertical datum, outlet location and channel geometry require field verification. WorldCover 2021 may not reflect recent development; built-up land is not directly connected impervious area. Resampling the approximately 250 m soil product to a 10 m grid adds no new soil information. The extended 24-year satellite rainfall series requires ground-gauge assessment. Rare return periods involve substantial extrapolation; the bootstrap intervals assume stationary, independent years and do not account for satellite bias or engineering uncertainty. Historical windows can overlap and are not necessarily complete storms. Each event starts with fresh initial abstraction; antecedent moisture adjustment, baseflow and explicit channel routing are excluded. Lower, reference and upper cases are coupled parameter scenarios, not statistical confidence bounds. Shared-input computational agreement is not independent calibration. No return-period flood, approved design discharge, hydraulic capacity, freeboard, scour depth, foundation or structural adequacy has been established.

This public repository contains selected maps, figures and aggregate findings. Private model databases, raw rainfall, restricted GIS and survey data, proprietary drawings and new computational scripts are excluded from this update. Evidence is the reported local computational output from 9–14 December 2026; the underlying datasets have not been independently rerun for this documentation.

**Attribution:** Copernicus GLO-30; GRASS GIS; [ESA WorldCover](https://esa-worldcover.org/en/data-access); [HYSOGs250m](https://doi.org/10.3334/ORNLDAAC/1566); NASA GPM IMERG V07; USACE HEC-HMS and HEC-DSS; NRCS SCS methodology; [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).

<!-- MARAVAL-R22-STATUS -->
## R22 - Strain compatibility and sectional shear

The 25 m trial reaches the assumed strand rupture strain in the baseline
material model. The conditional results do not establish a design resistance.

[Code and assumptions](research/R22/README.md) |
[Flexure sensitivity](research/R22/revisions/R22/flexure_sensitivity.csv) |
[Shear sensitivity](research/R22/revisions/R22/shear_sensitivity.csv)
<!-- MARAVAL-R56-STATUS -->

## R56 - Bridge Opening and Hydraulic Energy Sensitivity

R56 evaluates 80 deterministic hydraulic scenarios covering
five exploratory discharges, four bridge openings and four
assumed effective width loss conditions.

- [R56 technical report](research/R56/README.md)
- [Complete simulation dataset](research/R56/critical_energy_sensitivity.csv)
- [Reproducible Python code](research/R56/hydraulic_sensitivity.py)

![R56 opening sensitivity](research/R56/R56_01_Opening_Sensitivity.png)

![R56 energy threshold](research/R56/R56_02_Energy_Threshold.png)

These are idealised analytical results, not approved design
flood levels or verified bridge capacity.


<!-- MARAVAL-R57-STATUS -->

## R57 - Hydraulic Geometry and Energy Balance

R57 extends the hydraulic research to 720 normal-depth
scenarios and 2,160 conditional energy-balance scenarios.

- [Technical report](research/R57/README.md)
- [Interactive-browser report](research/R57/index.html)
- [Normal-depth dataset](research/R57/normal_depth_scenarios.csv)
- [Energy-balance dataset](research/R57/energy_balance_scenarios.csv)
- [HEC-RAS data requirements](research/R57/hecras_data_requirements.csv)
- [Reproducible Python code](research/R57/hydraulic_geometry.py)

![R57 specific energy](research/R57/R57_02_Specific_Energy.png)

All results remain conditional on hypothetical geometry
and are not approved engineering design values.


<!-- MARAVAL-R58-STATUS -->

## R58 - Longitudinal Hydraulic Profiles and Afflux

R58 introduces standard-step water surface profiles and
192 paired comparisons of unrestricted and restricted
hypothetical river geometry.

- [Technical report](research/R58/README.md)
- [Web report](research/R58/index.html)
- [Scenario summary](research/R58/scenario_summary.csv)
- [Longitudinal profiles](research/R58/longitudinal_profiles.csv)
- [Python model](research/R58/standard_step.py)

![Water surface profiles](research/R58/R58_01_Water_Surface.png)

![Conditional afflux](research/R58/R58_02_Afflux.png)

Research-stage calculations only. Survey geometry,
field calibration and independent hydraulic comparison
remain necessary.


<!-- MARAVAL-R58A-STATUS -->

## R58A - Numerical Verification and Uncertainty

R58A investigates computational mesh sensitivity,
hydraulic parameter uncertainty and analytical
verification of the standard-step hydraulic model.

- [Technical report](research/R58A/README.md)
- [Web report](research/R58A/index.html)
- [Verification checks](research/R58A/verification_checks.csv)
- [Mesh sensitivity](research/R58A/mesh_convergence.csv)
- [Parameter sensitivity](research/R58A/parameter_sensitivity.csv)
- [Combined uncertainty](research/R58A/combined_uncertainty.csv)
- [Python source](research/R58A/verification.py)

![Mesh sensitivity](research/R58A/R58A_01_Mesh_Convergence.png)

![Uncertainty envelope](research/R58A/R58A_02_Uncertainty_Envelope.png)

Research-stage results. Independent hydraulic
validation remains outstanding.


<!-- MARAVAL-R58B-STATUS -->

## R58B - Hydraulic Control and Solver Diagnostics

R58B reproduces the R58A experiment and investigates
unresolved subcritical hydraulic scenarios.

- [Technical report](research/R58B/README.md)
- [Web report](research/R58B/index.html)
- [Hydraulic diagnostics](research/R58B/hydraulic_diagnostics.csv)
- [Diagnostic summary](research/R58B/diagnostic_summary.csv)
- [PyCaret candidate dataset](research/R58B/pycaret_candidate_dataset.csv)
- [Python source](research/R58B/diagnostics.py)

![Hydraulic diagnostics](research/R58B/R58B_01_Diagnostics.png)

![Numerical resolution map](research/R58B/R58B_04_Resolution_Map.png)

Solver resolution does not establish physical bridge safety.
Independent hydraulic validation remains outstanding.


<!-- MARAVAL-R58C-STATUS -->

## R58C - Independent HEC-RAS Benchmark Preparation

Ten synthetic hydraulic benchmark scenarios have been
prepared for independent model comparison.

- [Technical protocol](research/R58C/README.md)
- [Web report](research/R58C/index.html)
- [Benchmark cases](research/R58C/benchmark_cases.csv)
- [Cross-section geometry](research/R58C/cross_section_metadata.csv)
- [Station elevations](research/R58C/station_elevation_points.csv)
- [Steady-flow conditions](research/R58C/steady_flow_conditions.csv)
- [Python reference profiles](research/R58C/python_reference_profiles.csv)
- [Comparison program](research/R58C/compare_hecras.py)

![Benchmark profiles](research/R58C/R58C_01_Reference_Profiles.png)

HEC-RAS execution and independent comparison remain pending.

