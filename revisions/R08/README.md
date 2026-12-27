# Maraval WTP bridge — R08 structural load-effect screening

**Conceptual screening only. Not for construction or design approval.**

## Scope

R08 extends the R04–R07 work with global, simply supported beam calculations.
It does not establish girder capacity, traffic loading, span adequacy,
foundation design or a safe deck elevation. The R07 hydraulic screen did not
verify the bridge opening. Support span and clear hydraulic opening must be
established separately.

## Assumptions from R04

The trial deck is 7.5 m wide with a 0.20 m structural slab, five assumed
prestressed girders and 0.075 m additional surfacing. R04 assumed the following
permanent line loads across the entire deck.

| Component | Assumed load, kN/m |
| --- | ---: |
| Deck slab | 37.5000 |
| All girders | 56.2500 |
| Surfacing | 12.9375 |
| Barriers | 10.0000 |
| Total | 116.6875 |

These are unverified estimates. The same line load is held fixed for all
trial support spans solely to isolate the effect of span. Actual girder
sections, weights and construction stages can change with span.

## Method

For a simply supported span L under a uniform line load w, each reaction
is wL/2 and the maximum global bending moment is wL²/8. For a unit point
load at distance x from the left support, the reactions are (L−x)/L and x/L.
The midspan moment influence ordinate is min(x, L−x)/2.

The output is for the whole superstructure under the assumed line load.
It must not be divided equally among girders to infer a design demand.
Unit-load outputs can support later analysis once actual vehicle loads,
lane layouts, distribution and applicable load combinations are established.
No traffic load model or load factors have been applied.

## Reproduce and test

    python structural_screen.py
    python -m unittest -v test_structural_screen.py

The script writes global_load_effects.csv and unit_load_influence.csv.
The tests check the R04 baseline, unit-load equilibrium, the influence-line
integral and invalid inputs.

## Outstanding design work

1. Confirm governing bridge design standards, design vehicle, lane loads,
   dynamic allowance, combinations and design life with the client and
   responsible bridge engineer. AASHTO LRFD is a possible reference to discuss;
   its adoption for this project has not been established.
2. Resolve the hydraulic opening, surveyed deck and soffit levels,
   road alignment, freeboard and scour requirements through the R07 workflow.
3. Select a viable girder section and layout, then analyse transverse load
   distribution, construction stages, prestress losses, flexure, shear,
   service stresses, deflection, fatigue and durability as applicable.
4. Check bearings, joints, abutments, foundations, geotechnical resistance,
   hydraulic actions and scour with site-specific information.
5. Obtain independent review by the responsible qualified bridge engineer
   before any design is issued.

## Reference

FHWA, Comprehensive Design Example for Prestressed Concrete Girder
Superstructure Bridge, illustrating staged dead-load treatment and girder
distribution. It is an example, not a confirmed governing standard here.

https://www.fhwa.dot.gov/bridge/lrfd/pscus052.cfm
