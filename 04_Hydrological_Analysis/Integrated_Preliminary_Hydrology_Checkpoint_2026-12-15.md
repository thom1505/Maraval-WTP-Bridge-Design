# Maraval WTP bridge — integrated preliminary hydrological assessment

**EXPLORATORY — NOT APPROVED FOR DESIGN**

24 years of satellite-derived annual maxima (2001–2024); 28,224 point scenarios; 39 selected native HEC-HMS checks; 19,500 conditional bootstrap runoff simulations. Native comparison is computational verification only.

| Rainfall return period | Parameter case | Duration (h) | Python mean peak (m³/s) | HMS endpoint peak (m³/s) | All-draw projected conditional 95% range (m³/s) |
|---:|---|---:|---:|---:|---:|
| 2 | lower | 120.0 | 40.241 | 40.402 | 33.270–45.654 |
| 2 | reference | 120.0 | 44.972 | 45.301 | 37.462–50.724 |
| 2 | upper | 120.0 | 52.311 | 53.018 | 44.000–59.259 |
| 5 | lower | 120.0 | 56.727 | 56.954 | 44.137–65.510 |
| 5 | reference | 120.0 | 62.539 | 63.000 | 49.323–71.947 |
| 5 | upper | 120.0 | 71.390 | 72.373 | 57.229–82.981 |
| 10 | lower | 120.0 | 67.232 | 67.512 | 50.209–78.092 |
| 10 | reference | 120.0 | 73.582 | 74.136 | 55.478–85.443 |
| 10 | upper | 120.0 | 83.146 | 84.309 | 64.056–97.648 |
| 25 | lower | 120.0 | 80.447 | 80.801 | 57.305–94.022 |
| 25 | reference | 120.0 | 87.375 | 88.054 | 63.026–102.818 |
| 25 | upper | 120.0 | 97.685 | 99.077 | 71.982–116.190 |
| 50 | lower | 120.0 | 90.306 | 90.717 | 62.686–106.565 |
| 50 | reference | 120.0 | 97.630 | 98.404 | 68.812–115.924 |
| 50 | upper | 72.0 | 108.459 | 109.877 | 76.506–131.130 |
| 100 | lower | 120.0 | 100.131 | 100.600 | 69.123–120.712 |
| 100 | reference | 120.0 | 107.824 | 108.694 | 75.366–131.304 |
| 100 | upper | 72.0 | 119.182 | 120.768 | 82.174–146.911 |
| 200 | lower | 120.0 | 109.972 | 110.502 | 76.191–134.554 |
| 200 | reference | 120.0 | 118.009 | 118.977 | 83.582–145.221 |
| 200 | upper | 12.0 | 130.078 | 131.587 | 93.924–167.050 |

## Interpretation and gates

The 95% ranges are conditional on the selected storm set, Gumbel sampling and fixed parameter cases. Projected draws use an exploratory order correction, not the original fitted distribution. Neither the parameter envelope nor its combination with rainfall percentiles represents a probability interval for actual floods. Rainfall frequency is not flood frequency. Native endpoint peaks and bootstrap mean peaks are different metrics; the sensitivity register is a list of separate exploratory steady-flow tests, not an adopted flow schedule. No quantile hydrograph is inferred.

Before design adoption: obtain gauge comparisons, observed discharge/flood marks, channel and bridge survey, hydraulic boundary conditions, roughness and debris/blockage assessments, scour and geotechnical investigations; assess moisture recovery, routing, baseflow, nonstationarity and independent engineering review. No automatic design approval.

## Computational verification and provenance — 15 December 2026

- 336 half-hour duration candidates through 168 hours; 28,224 labelled point scenarios, including 12,096 exact replays. No selected point winner at the upper duration boundary. This is bounded screening, not proof of the physical critical storm.
- 39 selected native HEC-HMS runs, 45,918 matched five-minute intervals; maximum absolute matched mean peak difference 1.0016%; maximum absolute volume difference 0.00000309%; maximum timing difference 5 minutes; zero reversals across 18 distinct current/prior comparisons. Numerical agreement does not imply field calibration.
- 500 paired-year Gumbel draws, 19,500 selected-case simulations; 406 of 3,500 return-period curves adjusted by exploratory log-order projection; largest node adjustment 5.913%. At 100 and 200 years, 377 and 326 originally consistent draws respectively. The original-consistent subset may be selection-biased; the projected all-draw sensitivity is not the original fitted distribution.
- 126 conditional intervals recalculated; 42 duration-retention and 42 steady-flow sensitivity register rows prepared. Percentiles do not define hydrographs or a flood exceedance probability.
- The seven-day storm family uses synthetic nested depths with minimum uniform blending as needed. Event SCS CN without moisture recovery may exaggerate antecedent wetting; the model is lumped, uncalibrated, and has no baseflow or explicit routing. No design discharge is adopted.

## Figures

![Figure 44 — Extended duration screening](Rainfall_Frequency_Figures/44_Maraval_Extended_Duration_Screening.png)

![Figure 45 — Storm consistency sensitivity](Rainfall_Frequency_Figures/45_Maraval_Consistency_Sensitivity.png)

![Figure 46 — Seven-day duration screening](Rainfall_Frequency_Figures/46_Maraval_Seven_Day_Duration_Screening.png)

![Figure 47 — Conditional rainfall sampling sensitivity](Rainfall_Frequency_Figures/47_Maraval_Conditional_Peak_Envelope.png)

Source: Phase 11G3, 11G4, 11G5B, 11H2, 11I1 and 11I2 console summaries and hash-checked local outputs. Raw rainfall, detailed registers, private HMS models, scripts, and local paths are not included in this checkpoint.
