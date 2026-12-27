# Maraval WTP bridge — R10 trial prestressed girder screen

**Conceptual study only. Not a design approval or construction document.**

## Design reference

The proposed reference remains AASHTO LRFD Bridge Design Specifications,
10th edition (2024), particularly Sections 3 (loads) and 5 (concrete).
Confirm the governing edition, errata, local requirements and vehicle loading
with the owner and responsible bridge engineer. The simplified calculations
here do not demonstrate AASHTO compliance.

AASHTO publication listing:
https://store.transportation.org/Item/PublicationDetail?ID=5377

FHWA prestressed girder example, illustrating stress and loss calculations
under an earlier edition:
https://www.fhwa.dot.gov/bridge/lrfd/pscus056.cfm
https://www.fhwa.dot.gov/bridge/lrfd/pscus054.cfm
FHWA shear example:
https://www.fhwa.dot.gov/bridge/lrfd/pscus057.cfm

## Trial section and assumptions

All inputs are editable in trial_inputs.json. The idealised I section has
1.20 m overall depth, 0.75 m wide flanges, a 0.20 m top flange, a 0.25 m
bottom flange and a 0.15 m web. Rectangular components do not overlap.
The bare area is 0.45 m². At an assumed 25 kN/m³ this gives 11.25 kN/m,
consistent with one fifth of the R08 girder weight. No actual product or
standard girder section has been selected.

The trial slab is 0.20 m thick with 1.50 m assumed effective width.
The slab-to-girder modulus ratio is 1.0. Effective width and modulus
ratio require verification. Prestress is assumed to act at 1.03 m below
the girder top, with 3,200 kN at transfer and 2,560 kN effective.
The 20% reduction is an assumption, not a calculated loss estimate.
Trial girder concrete strengths are 35 MPa at transfer and 45 MPa in
service. Slab concrete strength is assumed to be 35 MPa.

R09 whole-bridge live moments and reactions are multiplied by trial shares
of 0.25, 0.35 and 0.45. These are sensitivity inputs, not AASHTO
distribution factors. The R09 single-lane multiple-presence factor is
included once. Actual transverse distribution, lane loading and exterior
girder effects remain to be analysed.

## Method and results

Compression is positive. Bare-girder elastic stresses are calculated from
P/A plus eccentric prestress and sagging moment. Transfer includes girder
self-weight. The wet-deck stage adds the slab weight to the bare girder.
Service uses effective prestress and bare-girder stresses from girder and
wet-slab weight, then transformed composite stresses from barriers,
surfacing and live load. Time-dependent redistribution, creep, shrinkage,
transfer length and intermediate loss stages are omitted.

The illustrative Strength I demand uses 1.25 DC + 1.50 DW + 1.75 (LL+IM)
with the R09 presence-adjusted live load. Midspan moment and support
reaction are separate envelopes. The support reaction is not a shear
check at the code critical section. Other actions and combinations remain
outstanding.

A conditional flexural estimate assumes 2,400 mm² of strand, 1,600 MPa
strand stress at nominal resistance, a 0.85 rectangular compression
block factor and a 0.90 resistance factor. These are trial inputs, not
verified code values. The calculation balances strand tension with
concrete compression in the slab and uses the resulting lever arm.
It returns no capacity estimate if the block extends beyond the slab.
Strand stress at nominal resistance, strain compatibility, ductility,
minimum reinforcement and other code requirements are unverified.

The CSV contains 12 cases across 15, 20, 25 and 30 m assumed support
spans. The section is held fixed to isolate sensitivity. R09 hydraulic
openings and actual bearing spans must be established independently.

## Reproduce

Python 3, standard library only

    python -B -m unittest -v
    python -B girder_screen.py

The script writes girder_screen_results.csv. The included R09 CSV is a
snapshot of the input used. Tests check section integration, sign
conventions, dead-load reconciliation, sensitivity and block limits.

## Outstanding engineering work

Confirm the actual bridge geometry, survey, hydraulic opening, scour,
materials, girder section and strand layout. Calculate prestress losses
and transfer stresses along the member. Determine code-based distribution
and all applicable load combinations. Verify flexural resistance,
service stress limits, deflection, fatigue, shear and torsion, including
stirrups and critical sections, with actual reinforcement and code
procedures. Check bearings, substructure, foundations and construction
stages. Obtain independent review by the responsible qualified bridge
engineer before issuing a design.
