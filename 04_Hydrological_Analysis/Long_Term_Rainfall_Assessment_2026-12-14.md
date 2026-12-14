# Maraval WTP Bridge - Long-Term Rainfall Assessment

**Researcher:** Rheal Thomas

**Checkpoint:** 14 December 2026

**Status:** Computational rainfall analysis complete
through annual maxima. Frequency analysis and
physical validation pending.

## Executive Summary

The Maraval WTP Bridge hydrological investigation
has advanced from five years of historical rainfall
to a complete 24-year NASA GPM IMERG V07 database
covering 2001-2024.

The expanded investigation establishes a computational
foundation for rainfall frequency analysis, IDF curves,
design storms and subsequent bridge hydraulic modelling.

## 1. Historical Rainfall Integrity

| Parameter | Result |
|---|---:|
| Historical period | 2001-2024 |
| Years audited | 24 |
| Years passed | 24 |
| Source rainfall observations | 1,262,304 |
| Half-hour intervals | 420,768 |
| Missing observations | 0 |
| Duplicate observations | 0 |
| Integrity audit | PASS |

The audit included timestamp consistency, numerical
rainfall validation, source metadata, sampling
coordinates, image identifiers and SHA-256 fingerprints.

## 2. Independent Spatial Verification

| Parameter | Result |
|---|---:|
| Native IMERG resolution | 0.1 degree |
| Native CRS | EPSG:4326 |
| Catchment CRS | EPSG:32620 |
| DEM resolution | 30 m |
| Catchment cells | 14,564 |
| Catchment area | 13.1076 km2 |
| Intersecting IMERG pixels | 3 |
| Sampled coverage | 100% |
| Unsampled area | 0 m2 |
| Spatial audit | PASS |

### Verified Polygon Intersection Weights

| Cell | Centre allocation | Area km2 | Weight |
|---|---:|---:|---:|
| A | 11,233 | 10.109867805 | 77.12981632% |
| B | 2,757 | 2.478347278 | 18.90771215% |
| C | 574 | 0.519384917 | 3.96247152% |

The independent polygon intersection reproduced
the earlier raster-centre allocation counts.

Area reconciliation error was approximately
1.67E-06 square metres.

The refined weights account for partial catchment
cells intersecting native IMERG grid boundaries.

## 3. Catchment-Weighted Rainfall

Area-weighted precipitation rates were converted
to half-hour rainfall depths.

| Indicator | Result |
|---|---:|
| Weighted rainfall intervals | 420,768 |
| Mean annual rainfall | 1,636.40 mm |
| Wettest year | 2022 |
| Wettest annual rainfall | 2,209.85 mm |
| Driest year | 2015 |
| Driest annual rainfall | 1,270.86 mm |
| Maximum annual balance error | 2.27E-13 mm |
| Computational validation | PASS |

### Annual Rainfall Totals

| Year | Rainfall mm |
|---|---:|
| 2001 | 1455.247 |
| 2002 | 1669.991 |
| 2003 | 1401.566 |
| 2004 | 1918.212 |
| 2005 | 1785.613 |
| 2006 | 1687.407 |
| 2007 | 1639.452 |
| 2008 | 1688.247 |
| 2009 | 1517.276 |
| 2010 | 1833.479 |
| 2011 | 1854.631 |
| 2012 | 1671.420 |
| 2013 | 1638.974 |
| 2014 | 1541.010 |
| 2015 | 1270.861 |
| 2016 | 1553.808 |
| 2017 | 1766.871 |
| 2018 | 1495.844 |
| 2019 | 1309.533 |
| 2020 | 1368.069 |
| 2021 | 2013.044 |
| 2022 | 2209.848 |
| 2023 | 1501.226 |
| 2024 | 1481.965 |

## 4. Annual Maximum Rainfall

Moving rainfall windows were evaluated at seven
durations within each UTC calendar year.

All 168 annual maxima passed computational
validation. Cross-year sensitivity testing
identified zero changed year-duration pairs
within the available record.

| Duration | Mean maximum mm | Record depth mm | Intensity mm/h | Year |
|---|---:|---:|---:|---:|
| 30 min | 11.769 | 22.772 | 45.545 | 2022 |
| 60 min | 19.016 | 41.220 | 41.220 | 2022 |
| 120 min | 30.673 | 65.830 | 32.915 | 2023 |
| 180 min | 37.833 | 74.250 | 24.750 | 2023 |
| 360 min | 50.116 | 84.657 | 14.109 | 2023 |
| 720 min | 62.598 | 100.791 | 8.399 | 2022 |
| 1440 min | 74.516 | 121.911 | 5.080 | 2022 |

## 5. Significant Historical Storm Windows

The 5-6 October 2022 event produced the record
30-minute, one-hour, 12-hour and 24-hour depths.

The 27 June 2023 event produced the record
two-hour, three-hour and six-hour depths.

These windows overlap within each event and
are not independent storm observations.

## 6. Computational Workflow

```mermaid
flowchart TD
    A[Catchment delineation] --> B[Drainage verification]
    B --> C[24-year rainfall acquisition]
    C --> D[1.26 million observation audit]
    D --> E[Native IMERG verification]
    E --> F[Independent spatial weighting]
    F --> G[420768 weighted rainfall intervals]
    G --> H[168 annual rainfall maxima]
    H --> I[Gumbel and GEV modelling]
    I --> J[Uncertainty assessment]
    J --> K[IDF and DDF curves]
    K --> L[Design storm development]
    L --> M[Design flood hydrographs]
    M --> N[HEC-RAS bridge assessment]

    classDef completed fill:#dcfce7,stroke:#16a34a,color:#14532d
    classDef pending fill:#f1f5f9,stroke:#64748b,color:#334155

    class A,B,C,D,E,F,G,H completed
    class I,J,K,L,M,N pending
```

## 7. Next Research Stages

- Gumbel and GEV probability distributions.
- Statistical model comparison.
- Bootstrap confidence intervals.
- Return-period sensitivity.
- IDF and DDF curves.
- Design storm development.
- Rainfall-runoff simulation.
- HEC-HMS and HEC-RAS assessment.
- Bridge opening and scour assessment.
- Physical verification and engineering review.

## 8. Engineering Limitations

The computational audits establish internal
data integrity and spatial consistency, not
independent meteorological accuracy.

Local rainfall gauge validation, satellite bias
assessment and physical survey remain outstanding.

Native IMERG pixels are substantially larger than
the catchment. Area weighting does not resolve
subpixel rainfall variability.

The previously published Python and HEC-HMS
historical simulations retain their original
rainfall inputs. They have not been rerun with
the refined polygon intersection weights.

No final design rainfall, design discharge,
hydraulic capacity or structural adequacy has
been established.

## 9. Publication Scope

This report presents aggregate results from the
reported successful local computational audits
of 14 December 2026.

Raw rainfall, restricted GIS datasets, private
Python scripts and model databases remain local.

Data source: NASA GPM IMERG V07.

**Computational rainfall assessment complete through
annual maxima. Engineering validation outstanding.**