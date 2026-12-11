# Historical rainfall and flood modelling — figures 10–13

**Preliminary Engineering Assessment — Design Verification Pending**  
Maraval WTP Bridge | Research checkpoint: 10 December 2026

These figures complement the [historical rainfall and HEC-HMS assessment](../Historical_Rainfall_HEC_HMS_Assessment.md) and the existing [GIS hydrological atlas](../../03_GIS_Mapping/Hydrological_Atlas/README.md).

## Figure 10 — Annual catchment rainfall

![Annual catchment rainfall](10_Maraval_Annual_Rainfall.png)

Area-weighted IMERG V07 rainfall estimates for the five verified years (2020–2024). These are satellite estimates, not ground-gauge measurements.

## Figure 11 — Maximum rainfall depth by duration

![Maximum rainfall depth by duration](11_Maraval_Rainfall_Depth_Duration.png)

All 35 annual maxima across seven durations are shown. Durations are categorical on the horizontal axis. These are descriptive historical maxima, not intensity-duration-frequency or return-period curves.

## Figure 12 — Historical flood sensitivity

![Historical flood sensitivity](12_Maraval_Historical_Peak_Sensitivity.png)

Nine Python simulations compare coupled Curve Number and basin lag assumptions. The HEC-HMS marker represents the one verified reference simulation for 27 June 2023. Peak comparisons are preliminary because the Python series represents interval averages while the HEC-HMS series represents instantaneous samples. The scenarios are not confidence bounds or design floods.

## Figure 13 — Rainfall partition and runoff verification

![Rainfall partition and runoff verification](13_Maraval_Water_Balance_Verification.png)

The six-hour event rainfall partition reconciles to the stored rainfall depth. Integrated runoff volumes from the two shared-input models differ by 0.007446% relative to Python. This is computational consistency, not independent field calibration.

## Evidence and limitations

Sources: verified Phase 8F/9A numerical output and HEC-HMS DSS extraction log, 10 December 2026. The figures use reported aggregate results only; underlying local datasets have not been independently rerun. Historical rainfall frequency, local gauge calibration, survey verification and final design approval remain outstanding. Full time-series comparison is a subsequent figure, not fabricated from peak statistics. Raw rainfall, scripts and model databases are excluded from this publication.
