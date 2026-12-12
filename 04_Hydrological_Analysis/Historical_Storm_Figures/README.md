# Historical rainfall and flood modelling — Figures 10–33

**Engineering investigation:** Rheal Thomas  
**Study area:** Maraval, Trinidad and Tobago  
**Research checkpoint:** 11 December 2026  
**Status:** Preliminary Engineering Assessment — Design Verification Pending

[Technical assessment](../Historical_Rainfall_HEC_HMS_Assessment.md) | [GIS atlas](../../03_GIS_Mapping/Hydrological_Atlas/README.md)

Figures 10–18 retain the earlier computational checkpoints; Figures 19–23 extend the six-hour comparison to all three HEC-HMS parameter scenarios; Figures 24–28 consolidate all nine scenarios and one-hour recession convergence. Figures 29–33 document Phase 12 individual parameter sensitivity and deterministic factorial envelopes.

## Figure 10 — Annual catchment rainfall

![Annual catchment rainfall](10_Maraval_Annual_Rainfall.png)

Catchment-weighted IMERG estimates for 2020–2024.

## Figure 11 — Historical maximum rainfall depth by duration

![Historical maximum rainfall depth by duration](11_Maraval_Rainfall_Depth_Duration.png)

35 annual maxima across seven durations; not a return-period or IDF curve.

## Figure 12 — Historical flood sensitivity

![Historical flood sensitivity](12_Maraval_Historical_Peak_Sensitivity.png)

Nine Python scenarios and the initial HEC-HMS reference peak; native sampling conventions differ.

## Figure 13 — Reference water balance

![Reference water balance](13_Maraval_Water_Balance_Verification.png)

Shared-input reference model water balance and runoff comparison.

## Figure 14 — Historical rainfall hyetograph

![Historical rainfall hyetograph](14_Maraval_Storm_Hyetograph.png)

Original half-hourly rainfall for the six-hour June 2023 window.

## Figure 15 — Reference comparative hydrographs

![Reference comparative hydrographs](15_Maraval_Comparative_Hydrographs.png)

102 matched five-minute intervals.

## Figure 16 — Reference cumulative runoff

![Reference cumulative runoff](16_Maraval_Cumulative_Runoff.png)

Integrated reference model volumes.

## Figure 17 — Reference discharge residuals

![Reference discharge residuals](17_Maraval_Discharge_Residuals.png)

HEC-HMS minus Python over matched intervals.

## Figure 18 — Historical sensitivity scenarios

![Historical sensitivity scenarios](18_Maraval_Flood_Scenarios.png)

Three Python scenarios and the original HEC-HMS reference.

## Figure 19 — HEC-HMS sensitivity hydrographs

![HEC-HMS sensitivity hydrographs](19_Maraval_HECHMS_Sensitivity_Hydrographs.png)

Three extracted instantaneous discharge series at the bridge sink.

## Figure 20 — Cross-model peak comparison

![Cross-model peak comparison](20_Maraval_Cross_Model_Peaks.png)

Matched five-minute interval-average peaks.

## Figure 21 — Cumulative runoff sensitivity

![Cumulative runoff sensitivity](21_Maraval_Cumulative_Runoff_Sensitivity.png)

Trapezoidally integrated bridge discharge.

## Figure 22 — Rainfall partitioning

![Rainfall partitioning](22_Maraval_Rainfall_Partitioning.png)

Effective precipitation and losses under identical rainfall.

## Figure 23 — Discharge residual sensitivity

![Discharge residual sensitivity](23_Maraval_Discharge_Residual_Sensitivity.png)

Matched-interval HEC-HMS minus Python differences for all three cases.

## Figure 24 — Nine Scenario Peaks

![Native instantaneous peaks across all nine HEC-HMS historical scenarios.](24_Maraval_Nine_Scenario_Peaks.png)

Native instantaneous peaks across all nine HEC-HMS historical scenarios.

## Figure 25 — Historical Hydrograph Response

![Elapsed-time hydrographs for the original common simulation windows.](25_Maraval_Historical_Hydrograph_Response.png)

Elapsed-time hydrographs for the original common simulation windows.

## Figure 26 — Matched Runoff Volumes

![Original matched-window integrated volume; extended one-hour results reported separately.](26_Maraval_Matched_Runoff_Volumes.png)

Original matched-window integrated volume; extended one-hour results reported separately.

## Figure 27 — Cross Model Error

![Matched interval-average peak differences and RMSE, not observed-flow errors.](27_Maraval_Cross_Model_Error.png)

Matched interval-average peak differences and RMSE, not observed-flow errors.

## Figure 28 — Recession Convergence

![One-hour recession extension recovers remaining runoff without altering the original hydrograph.](28_Maraval_Recession_Convergence.png)

One-hour recession extension recovers remaining runoff without altering the original hydrograph.

## Figure 29 — Individual parameter sensitivity

![Individual parameter sensitivity](29_Maraval_Individual_Parameter_Sensitivity.png)

Seven six-hour cases, comparing each implementation against its own reference.

## Figure 30 — Historical scenario envelopes

![Historical scenario envelopes](30_Maraval_Historical_Scenario_Envelopes.png)

Minimum, reference and maximum peaks and volumes over 27 parameter combinations per window.

## Figure 31 — Pointwise hydrograph envelopes

![Pointwise hydrograph envelopes](31_Maraval_Hydrograph_Envelopes.png)

Pointwise ranges across scenarios; the envelope boundary need not be a realizable hydrograph.

## Figure 32 — Factorial contributions

![Factorial contributions](32_Maraval_Factorial_Contributions.png)

Arithmetic factorial variation shares for peak, volume and timing, not probabilities.

## Figure 33 — Conditional sensitivity ranges

![Conditional sensitivity ranges](33_Maraval_Conditional_Sensitivity.png)

Conditional ranges at fixed levels of the other two factors.

## Interpretation and limitations

The 27 June 2023 six-hour event used 84.660 mm of identical catchment-weighted rainfall. The three matched comparisons span 102 five-minute intervals; RMSE ranges from 0.967 to 1.179 m³/s. Relative integrated volume discrepancies are approximately 0.0150%, 0.0074% and 0.0011%. The scenarios are not confidence limits or return-period floods; gauge calibration, survey verification and design flood selection remain pending. Small HEC-HMS recession tails remain. Evidence: reported local Phase 9K, 10E and 10F outputs, 10–11 December 2026. Raw data and new scripts are excluded.


The six-hour window produces the largest peak in all three coupled scenarios in both implementations. Matched peak differences range from -2.626% to +6.448%; RMSE ranges from 0.642 to 1.829 m³/s. Absolute matched-window volume differences do not exceed 0.5375%. Matched peak endpoints agree within five minutes. This is shared-input computational consistency, not independent calibration or a quantified prediction uncertainty.

The 60-minute and 1440-minute windows overlap on 5 October 2022 and are not independent events. The 360-minute window is from 27 June 2023. Comparisons use source-aligned elapsed time: the earlier six-hour HMS control retained Trinidad local-time metadata while the input clock labels were taken from UTC rainfall. Absolute physical timestamps require confirmation before field comparison. Original five-minute common windows are retained; the original six-hour and 24-hour Phase 11 recession windows were not extended in that phase. Phase 12 subsequently extended the six-hour reference and individual sensitivity cases; all 81 Python factorial cases use the longer recession. No design discharge or return period is adopted.

Phase 12 uses 81 Python combinations across three historical windows and seven paired six-hour sensitivity runs. Grid shares are not probabilistic; pointwise hydrograph envelopes are not necessarily realizable single hydrographs. Refer to the technical assessment for numerical results and limitations.
