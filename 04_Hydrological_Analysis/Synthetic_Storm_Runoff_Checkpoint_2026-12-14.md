# Synthetic storm and rainfall-runoff verification checkpoint

**Maraval Water Treatment Plant bridge | 14 December 2026 | Phase 11F**

**Status: exploratory computational assessment; not approved for design.**

## 1. Basis and methodology

The 13.1076 km² delineated catchment was assessed with an area-weighted 2001–2024 IMERG V07 half-hour rainfall database (420,768 intervals). Annual maxima for seven durations supported preliminary Gumbel and GEV fits and paired-year bootstrap assessment. Gumbel is retained provisionally as the reference model, with GEV documented as an alternative. Neither model is an approved design rainfall basis.

Phase 11A generated 196 labelled storms (168 distinct profiles within their return-period/duration groups) for seven rainfall return periods, seven durations and four temporal patterns. All 196 passed the implemented rainfall-depth and nested-window checks. The storm blocks are interpolated between fitted DDF nodes, not observed storm sequences. No additional area-reduction factor was applied to the already area-weighted depths.

Phase 11B evaluated 588 labelled direct-runoff scenarios using three coupled SCS curve-number, initial abstraction and lag parameter sets, a mass-integrated triangular unit hydrograph approximation and a five-minute time step. Uniform subdivision of half-hour rainfall supplies no new sub-half-hour information. No baseflow or explicit channel routing is included. A 330-minute zero-rain recession was included, and a 2.5-minute computation was aggregated to the five-minute basis for numerical screening.

Phase 11C selected 27 distinct native HEC-HMS cases. Phase 11D executed three 100-year rainfall pilot cases, then Phase 11E executed the full 27-case batch (including those three cases) in HEC-HMS 4.14. The comparison uses adjacent native instantaneous discharge samples averaged trapezoidally to approximate five-minute interval means. Native instantaneous peaks are reported separately.

## 2. Computational verification

| Indicator | Result |
|---|---:|
| Initial Python scenarios | 588 |
| Native HEC-HMS batch runs | 27 |
| Matched five-minute intervals | 6,972 |
| Native comparison review flags | 0 |
| Matched peak difference range | -1.105% to +6.537% |
| Maximum absolute matched peak timing difference | 5 min |
| Hydrograph RMSE range | 0.229–1.620 m³/s |
| Hydrograph MAE range | 0.095–0.924 m³/s |
| Maximum absolute runoff volume difference | 0.00001634% |
| Maximum rainfall reconciliation error | 0.00000249 mm |
| Original historical model inputs | Reported unchanged |

Comparison thresholds of 10% peak and 1% volume are exploratory review criteria, not design acceptance standards. Agreement between two implementations with related model assumptions is computational verification, not physical calibration.

## 3. Native HEC-HMS and Python peak comparison

The table reports the Python-selected critical late-peaking storms for each rainfall return period and parameter group. Each cell contains Python five-minute mean peak / native HEC-HMS instantaneous sampled peak (m³/s). These are distinct peak definitions; matched peak errors above use the estimated HEC-HMS interval means instead.

| Rainfall return period (years) | Critical tested duration (h) | Lower | Reference | Upper |
|---:|---:|---:|---:|---:|
| 2 | 24 | 30.017 / 29.941 | 35.381 / 35.396 | 44.393 / 44.770 |
| 5 | 24 | 45.058 / 44.947 | 51.795 / 51.870 | 62.864 / 63.437 |
| 10 | 24 | 55.739 / 55.628 | 63.304 / 63.422 | 75.543 / 76.263 |
| 25 | 24 | 69.843 / 69.742 | 78.358 / 78.543 | 91.902 / 92.825 |
| 50 | 12 | 80.940 / 80.866 | 90.073 / 90.331 | 104.420 / 105.517 |
| 100 | 12 | 92.655 / 92.635 | 102.304 / 102.666 | 117.264 / 118.565 |
| 200 | 12 | 104.455 / 104.495 | 114.571 / 115.043 | 130.078 / 131.587 |

For the tested 100-year rainfall input, the 12-hour late-peaking profile gives native instantaneous sampled peaks of 92.635, 102.666 and 118.565 m³/s for lower, reference and upper parameter sets. The largest native peak in the 27-case batch is 131.587 m³/s for the 200-year rainfall upper parameter scenario. These values are not adopted design discharges and the rainfall return period is not the flood return period.

## 4. Critical duration refinement (Phase 11F)

The 30-minute to 24-hour duration grid was expanded from seven to 48 durations, with seven return periods, four temporal patterns and three parameter cases. The 4,032 simulations include the original 588 and 3,444 additional labelled scenarios. All original peak, fine-step peak and volume results were reproduced with zero difference. The maximum fine-step peak change was 4.003%, below the selected 5% exploratory review threshold; zero cases were flagged. All 21 coarse and fine critical groups retained their original selected scenarios. No new critical case needs native verification within this tested grid.

Twelve of the 21 groups (2-, 5-, 10- and 25-year rainfall inputs across all three parameter cases) peak at the 24-hour upper boundary. This is unresolved, not proof that 24 hours is the physical critical duration. The 50-, 100- and 200-year groups peak at 12 hours within the tested range. Interpolated intermediate durations do not add independent rainfall observations.

## 5. Figures

![Figure 37: 100yr 60min Storm Patterns](Rainfall_Frequency_Figures/37_Maraval_100yr_60min_Storm_Patterns.png)

![Figure 38: 100yr 360min Storm Patterns](Rainfall_Frequency_Figures/38_Maraval_100yr_360min_Storm_Patterns.png)

![Figure 39: 100yr 1440min Storm Patterns](Rainfall_Frequency_Figures/39_Maraval_100yr_1440min_Storm_Patterns.png)

![Figure 40: Critical Duration Screening](Rainfall_Frequency_Figures/40_Maraval_Critical_Duration_Screening.png)

![Figure 41: 100yr Peak Envelope](Rainfall_Frequency_Figures/41_Maraval_100yr_Peak_Envelope.png)

![Figure 42: 100yr Critical Hydrographs](Rainfall_Frequency_Figures/42_Maraval_100yr_Critical_Hydrographs.png)

![Figure 43: Refined Duration Screening](Rainfall_Frequency_Figures/43_Maraval_Refined_Duration_Screening.png)

## 6. Restart point and remaining engineering work

**Next: Phase 11G.1 – multi-day rainfall annual maxima and frequency analysis.** Extract 36-, 48- and 72-hour annual maxima from the existing 24-year half-hour record; reproduce the 24-hour results before fitting the new durations. The extension is prepared but has not been executed on actual project data at this checkpoint. Then review duration consistency and uncertainty, extend storm and runoff screening, verify any newly selected cases with native HEC-HMS, and propagate rainfall and parameter uncertainty.

Gauge comparison, satellite rainfall bias, stationarity and independence assessment, observed discharge calibration, survey, adopted design criteria, HEC-RAS hydraulic modelling, scour, geotechnical assessment, structural design and independent engineering review remain outstanding. The 24-year record limits confidence in extrapolated rare-event rainfall. The reported parameter envelopes are not confidence bounds.

## 7. Provenance

Results transcribed from the project console summaries for Phases 11A–11F, dated 14 December 2026. Figure SHA-256 values are checked against the source phase summaries before publication. The private datasets, model files, scripts, DSS records and full simulation outputs are retained locally and are not included in this public checkpoint.
