# Maraval WTP Bridge - Rainfall Frequency and Uncertainty Assessment

**Researcher:** Rheal Thomas

**Research checkpoint:** 14 December 2026

**Status:** Preliminary statistical assessment complete.
Not approved for engineering design.

## 1. Research purpose

This assessment extends the verified 24-year
catchment rainfall investigation into extreme-value
frequency analysis and statistical uncertainty
evaluation.

The underlying dataset comprises 420,768 weighted
half-hour rainfall intervals and 168 annual maxima
covering seven rainfall durations from 2001 to 2024.

## 2. Statistical methodology

Gumbel and Generalized Extreme Value (GEV)
distributions were fitted using maximum likelihood
estimation.

Seven durations and seven return periods were
evaluated, producing 98 model-specific estimates.

Uncertainty was assessed using 500 paired-year
bootstrap replicates and 2,352 leave-one-year-out
return-level estimates.

## 3. Computational verification

| Indicator | Result |
|---|---:|
| Probability distributions fitted | 14 |
| Return-period estimates | 98 |
| Bootstrap replicates | 500 |
| Bootstrap model fits | 7,000 |
| Failed bootstrap fits | 0 |
| Leave-one-year-out estimates | 2,352 |
| Gumbel reference estimates | 49 |
| GEV alternative estimates | 49 |
| Gumbel point consistency flags | 0 |
| GEV point consistency flags | 1 |
| GEV stability review flags | 7 |

## 4. Provisional model preference

Gumbel returned lower AICc at all seven durations,
narrower 100-year bootstrap intervals and smaller
leave-one-year-out sensitivity than GEV.

The AICc differences are modest and do not
conclusively reject the alternative distribution.

The largest bootstrap duration-consistency
violation frequency among tested comparisons
was 4.6% for Gumbel and 53.6% for GEV.

The independently fitted 200-year GEV depth
decreases between the 12-hour and 24-hour durations.

GEV remains an alternative sensitivity model.
Gumbel is retained as the provisional computational
reference, not an approved design distribution.

## 5. Preliminary 100-year rainfall estimates

All rainfall depths and confidence limits are in mm.

| Duration | Gumbel depth | Intensity mm/h | Lower 95% | Upper 95% |
|---|---:|---:|---:|---:|
| 30 min | 24.085 | 48.170 | 18.741 | 29.570 |
| 60 min | 38.054 | 38.054 | 28.975 | 49.571 |
| 120 min | 62.448 | 31.224 | 49.998 | 77.576 |
| 180 min | 76.628 | 25.543 | 63.417 | 90.731 |
| 360 min | 95.089 | 15.848 | 78.190 | 111.121 |
| 720 min | 119.000 | 9.917 | 94.764 | 141.726 |
| 1440 min | 129.197 | 5.383 | 103.199 | 154.551 |

## 6. Engineering figures

### Figure 34 - Preliminary DDF curves

![Preliminary DDF curves](Rainfall_Frequency_Figures/34_Maraval_Preliminary_DDF.png)

### Figure 35 - Preliminary IDF curves

![Preliminary IDF curves](Rainfall_Frequency_Figures/35_Maraval_Preliminary_IDF.png)

### Figure 36 - Statistical model uncertainty

![Statistical model uncertainty](Rainfall_Frequency_Figures/36_Maraval_100yr_Model_Uncertainty.png)

## 7. Engineering implications

The results provide a computational basis for
investigating synthetic storm profiles, rainfall-runoff
response, critical storm duration and preliminary
flood discharge sensitivity.

The subsequent hydraulic investigation will evaluate
bridge opening requirements, flood levels, afflux,
freeboard and scour.

## 8. Limitations

The rainfall record contains only 24 annual observations
per duration. Rare return periods therefore require
substantial statistical extrapolation.

Bootstrap confidence intervals are marginal estimates
of sampling uncertainty under assumed independent
and stationary annual observations. They are not
simultaneous confidence bands, predictive intervals
or complete engineering uncertainty bounds.

No absolute goodness-of-fit acceptance, gauge bias
correction, measured-flow calibration, approved design
return period or final design discharge has been
established.

The satellite rainfall resolution does not resolve
subpixel rainfall variability or sub-30-minute extremes.

Survey data, field validation, applicable design
criteria and independent engineering review remain
necessary.

## 9. Publication scope

This document reports aggregate results from the
successful local Phase 10A, 10B and 10C outputs.

The three published figures were checked against
their reported SHA-256 fingerprints.

Raw rainfall databases, bootstrap arrays and
private computational scripts remain local.

[Earlier long-term rainfall assessment](Long_Term_Rainfall_Assessment_2026-12-14.md)

**Preliminary computational results only.
Not approved for design.**