# R39 — Integrated preliminary design review

**Research screening only. Not for construction, procurement or approval.**

This review combines the R32 trial midspan flexure ratio with the R35 straight-grade and clearance inequalities. It does not model flood hydraulics or establish code compliance. No case is a completed design.

## What is calculated

For each inherited R32 span and assumed live-load share, the ratio is trial midspan Mu divided by the model φMn. A ratio at or below 1 meets this single arithmetic comparison only. R32 uses a trial section and simplified load distribution. Its resistance and loads require independent verification, including the governing section and load combinations.

The grade screen uses hypothetical water levels of 16.5, 18, 19.5 and 21 m, a 1 m freeboard, a 1.4 m structural depth, 8% grade, and equal 20, 30 or 40 m straight runs. The 17.532 and 17.663 m ties are printed-label proxies from R30. They are not surveyed road tie points. A common datum is assumed for arithmetic only. These values are not approved criteria or forecast water levels.

The minimum top level from clearance is W + F + d. Each tie z with horizontal run L imposes z − gL ≤ top ≤ z + gL, where g is grade as a fraction. The intersection is reported in integrated_cases.csv. A nonempty interval and a midspan ratio ≤ 1 are the two arithmetic screens. Actual hydraulic opening, span, structural depth and approach geometry must be resolved together. The screen does not infer hydraulic capacity from bearing spacing.

## Example

At hypothetical W = 18 m, the clearance-controlled top is 20.4 m. A 20 m run each side limits the top to 19.132 m, leaving a 1.268 m gap. At 40 m the interval is 20.400–20.732 m. These calculations omit pavement offsets, vertical curves, sight distance and other road requirements. They do not establish a safe deck level.

The 108 combinations include 28 meeting both arithmetic screens. Cases are equally enumerated scenarios, not probabilities. The comparison holds the trial structural depth fixed across spans. No shear resistance, transfer, fatigue, deck, substructure, scour or foundation acceptance is included.

## Files and reproduction

- [Integrated cases](integrated_cases.csv) contain all scenario inputs and results.
- [Conditional plots](conditional_screens.svg) show the model ratio and grade bounds.
- [Design decisions](design_decisions.csv) identify evidence and proposed reviewers.
- [R32 source table](../R32/trial_screen.csv) supplies the trial structural values.
- [Screen code](integrated_screen.py), [tests](test_integrated_screen.py) and [figure code](build_figures.py) are included.

From this directory run `python integrated_screen.py` and `python -m unittest test_integrated_screen.py`. To regenerate the plot, install matplotlib and run `python build_figures.py`.

## Design release requirements

Obtain the survey benchmark and point data, hydraulic design and check events, water levels on the same datum, scour and ground investigation, and owner-approved design criteria. Verify traffic and utility loads, structural strength and serviceability, detailing, foundations, approaches and construction staging. A responsible qualified bridge engineer and independent checker must review the coordinated design before any construction issue.

For background, FHWA's [HEC-18, Evaluating Scour at Bridges, fifth edition](https://www.fhwa.dot.gov/engineering/hydraulics/pubs/hif12003.pdf) describes scour assessment. It is a reference, and its applicability to this project requires confirmation.
