# R32 — Preliminary bridge concept review

This is a concept package for discussion. It is not a construction drawing, a verified design or an approval. The surveying team produced and verified Layout2, as reported by the project user. The original drawing is in [R31](../R31/Layout2_Survey_Drawing.pdf).

## Drawings

- [General arrangement](general_arrangement.png) overlays an illustrative 15 m bearing spacing and 3.3 m trial deck on the supplied plan. The proposed lines are not surveyed bearing positions.
- [Longitudinal profile](longitudinal_profile.svg) separates R30's projected printed levels from a schematic bridge elevation. The schematic deck top is assigned zero in an arbitrary local reference. It has no established connection to the survey datum.
- [Trial transverse section](trial_transverse_section.svg) illustrates three 1.2 m-spaced I-girders, a 0.20 m slab and 1.20 m girder depth. It omits reinforcement, bearings, barriers, utilities and construction details.
- [River investigation sections](river_sections.png) shows possible transect locations. The 10 m offsets and 20 m drawn lengths are illustrative. Bed points, water levels and flow direction are unknown.
- [Concept review PDF](Maraval_R32_Concept_Review.pdf) collects the figures and screening table.

## Calculation assumptions

The interior-girder screen uses the R09 single-lane moving-load method, R10 staged elastic stress method and trial load factors, and the R22 slab-only strain-compatibility model. The assumed slab strip and effective width are 1.20 m, slab weight is 5.76 kN/m, girder weight 11.25 kN/m, barrier allowance 2.0 kN/m per girder and surfacing allowance 2.07 kN/m. Barrier distribution is not verified. Prestress at transfer and effective prestress are 3,200 and 2,560 kN, with 2,400 mm² of strand. Trial concrete strengths are 45 MPa for the girder and 35 MPa for the slab. The flexure model assumes 1,860 MPa strand ultimate strength, 195,000 MPa modulus, 0.0002 decompression strain and a trial resistance factor of 0.90.

The 15, 20 and 25 m spans and 35%, 45% and 55% live-load shares are scenarios. The 15 m span is an illustrative choice near the drawn edge length. No survey establishes bearing spacing or deck width. The shares have not been calculated from a verified transverse model. The R32 loads differ from R31 because the trial slab strip changed.

The flexure model assumes bonded strands, plane sections and compression confined to the slab. Its resistance is a model output. It does not establish code compliance, ductility, actual prestress losses or a reinforcement layout. The support shear is a demand only. A ratio above 1 means the trial midspan demand exceeds the model value in that scenario. These calculations do not establish the governing section or design resistance.

## Reproduce

From this folder run:

    python design_screen.py
    python -m unittest test_design.py

To regenerate the figures, install pymupdf, pillow, matplotlib and numpy, then run:

    python build_drawings.py

The scripts require the R22 R09/R10 archive, the R30 road labels and the R31 original PDF in their repository locations.

## Open design decisions

Request the survey datum, control and point coordinates, bed and bank sections, deck and bearing levels. Confirm design vehicles and any water pipes or other utilities, geometry, governing standards, material properties and the load distribution. Establish design flood, hydraulic opening, scour and foundation conditions. Complete strength, service, fatigue, shear, transfer, anchorage, detailing, erection, bearing and substructure checks with qualified independent review.

**Concept only. Not for construction.**
