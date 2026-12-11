# Historical rainfall and flood modelling — Figures 10–23

**Engineering investigation:** Rheal Thomas  
**Study area:** Maraval, Trinidad and Tobago  
**Research checkpoint:** 11 December 2026  
**Status:** Preliminary Engineering Assessment — Design Verification Pending

[Technical assessment](../Historical_Rainfall_HEC_HMS_Assessment.md) | [GIS atlas](../../03_GIS_Mapping/Hydrological_Atlas/README.md)

Figures 10–18 retain the earlier computational checkpoints; Figures 19–23 extend the comparison to all three HEC-HMS scenarios.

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

## Interpretation and limitations

The 27 June 2023 six-hour event used 84.660 mm of identical catchment-weighted rainfall. The three matched comparisons span 102 five-minute intervals; RMSE ranges from 0.967 to 1.179 m³/s. Relative integrated volume discrepancies are approximately 0.0150%, 0.0074% and 0.0011%. The scenarios are not confidence limits or return-period floods; gauge calibration, survey verification and design flood selection remain pending. Small HEC-HMS recession tails remain. Evidence: reported local Phase 9K, 10E and 10F outputs, 10–11 December 2026. Raw data and new scripts are excluded.
