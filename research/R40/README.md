# R40 — Hydraulic input readiness and foundation evidence

**Preliminary calculation only. No Maraval design flood level or foundation has been established. Not for construction.**

## What changed

The included Python tool integrates a piecewise-linear, single-valley cross section and solves the SI Manning equation for a uniform-flow stage. It accepts a documented section, discharge, roughness and energy slope. The section must have strictly increasing stations and strictly sloping sides, with an optional flat bed. The lower of the two end elevations limits the calculation. The tool does not extrapolate past that limit.

The equation is Q = A (A/P)^(2/3) sqrt(Sf) / n. It assumes uniform flow and a single roughness. It does not calculate bridge backwater, contraction, pressure flow, floodplain flow, routing, scour or geotechnical resistance. The energy slope must be justified for the uniform-flow assumption. A returned stage is a numerical root within the section limits. Unusual section shapes can yield non-unique roots. The code does not verify the source or suitability of inputs.

## Illustration

The 27 cases use three hypothetical R05 peak scenarios and a fictional trapezoid with a 20 m bed, 2H:1V sides and 8 m bank height in an arbitrary local reference. Roughness and slopes are assumed. Two cases exceed conveyance at the section's bank limit and are left without a stage. These are not Maraval survey geometry, observed flows, return-period floods or predicted water levels.

[Cases](synthetic_sensitivity.csv) · [Plot](fictional_depth_sensitivity.svg) · [Foundation evidence](foundation_evidence.csv)

## Use with reviewed data

Copy [input template](inputs.template.json) and [section template](survey_section.template.csv) into a private working directory. Populate the section with surveyed station and elevation pairs in metres and document the vertical datum, discharge, roughness and slope sources in the JSON. The template intentionally has no values. If the actual section contains benches, multiple channels, vertical segments or complex floodplain geometry, use a suitable hydraulic model instead of forcing it into this simplified tool.

From this folder run `python normal_depth.py --inputs path/to/inputs.json`. For synthetic cases run `python synthetic_cases.py` and `python -m unittest test_normal_depth.py`. The synthetic script reads `revisions/R05/summary.csv` from the repository root. To regenerate the plot install matplotlib and run `python build_figure.py`.

## Next engineering work

Obtain survey control and river sections, confirm event criteria and hydrology, and establish hydraulic boundary conditions. Model the bridge and floodplain with appropriate methods, check sensitivity and validate against observations where available. Obtain geotechnical investigation and assess scour before selecting foundations or founding levels. See the [foundation evidence register](foundation_evidence.csv). Have the responsible engineers independently review the coordinated design.

The USACE [HEC-RAS Hydraulic Reference Manual](https://www.hec.usace.army.mil/software/hec-ras/documentation/HEC-RAS_Hydraulic_Reference_Manual_v6.5.pdf) describes hydraulic computations including subdivision of conveyance. This script is a separate simplified calculation, not HEC-RAS. Confirm governing local requirements with the asset owner.
