# R33 — Hydraulic clearance and decision register

Layout2 is the survey drawing produced and verified by the surveying team, as reported by the project user. The surveying team reports mean sea level (MSL) for elevations, but the sheet does not name a vertical datum or benchmark or provide surveyed bed sections or a design water surface. R32's 15 m trial bearing spacing does not establish a 15 m clear hydraulic opening.

## Scope

R33 is a sensitivity exercise, not a calibrated hydraulic model. It selects the lowest, 18th-ranked and highest peak from the 36 R05 hypothetical storms. These are scenario ranks, not return periods. The R05 storms and runoff assumptions require hydrological review. None of the selected flows is an approved design discharge.

For each trial clear width b, depth y, skew angle θ and blockage fraction f, the screen assumes a rectangular opening with effective width b cos(θ) (1−f). Skew is measured from a crossing perpendicular to the assumed flow. The area is effective width times imposed depth, and velocity is Q/area. The Froude number uses the rectangular depth. The critical depth and minimum specific energy are idealised lossless values. They do not predict flood level, afflux, scour, actual velocity or bridge capacity. Large velocities in the imposed scenarios highlight the need for a hydraulic model and do not establish a feasible opening.

## Freeboard worksheet

For a common verified vertical datum, available freeboard is the elevation of the lowest soffit minus the design water-surface elevation. If the structural slab top is the reference and depth is measured to the lowest obstruction, the trial expression is:

    margin = deck structural top − structural depth − water surface − required freeboard

R32's 1.40 m is a trial slab-plus-girder depth. Confirm actual soffit and utilities or other obstructions. Required freeboard must come from the applicable criteria. No actual water surface or required freeboard is supplied. The template deliberately leaves these and the deck level blank. Matching datum names in the worksheet only checks the text; it does not verify the datum.

## Reproduce

Run from this folder

    python hydraulic_screen.py
    python hydraulic_screen.py --clearance-input clearance_inputs.template.json
    python -m unittest test_hydraulic.py

The script reads `revisions/R05/summary.csv` from the repository root. For the plots and three-page PDF, install matplotlib and run `python build_figures.py`.

## Decision process

The [decision register](decision_register.csv) lists suggested responsibilities and outstanding evidence. Confirm responsibilities with the asset owner. Request the surveying team's control records and cross-sections, establish the design flood and model boundary conditions, then assess clearance, scour and foundations together. Select a span only after the hydraulic and structural requirements are coordinated and independently reviewed.

For background on scour evaluation, see [FHWA HEC-18](https://www.fhwa.dot.gov/engineering/hydraulics/library_arc.cfm?id=151&pub_number=17). Confirm applicable local requirements with the owner. This screen does not implement HEC-18.

**Research only. Not for construction or design approval.**
