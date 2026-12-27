# Maraval WTP bridge — R13 elastic deflection and camber

**Preliminary screening only. No serviceability compliance or construction camber has been established.**

## Scope and assumptions

R13 estimates immediate elastic midspan movement for the R10 trial girder.
It covers 15, 20, 25 and 30 m simple spans. The trial girder geometry,
loads and prestress forces come from R10. Transfer modulus is assumed
to be 28 GPa. Service modulus is varied over 28, 32 and 36 GPa. The slab
and girder are assumed to have equal service modulus, as in R10's
transformed section. These moduli are trial inputs, not measured values.

The model assumes uncracked, constant stiffness at each stage, full
composite action after the deck hardens, a straight tendon at the R10
centroid and a constant eccentric prestress moment. Downward displacement
is positive. Negative values indicate upward camber.

## Method

For a uniform load w on a simply supported beam, midspan displacement is
5 w L^4 / (384 EI). A constant eccentric prestress moment P e produces
an upward displacement P e L^2 / (8 EI). The transfer and wet-deck
stages use bare-girder inertia and transfer modulus. The assumed prestress
loss is applied after composite action, as an incremental moment using
the composite centroid and service stiffness. Superimposed dead load
uses composite stiffness. This is an idealised staging assumption.
Actual loss timing, tendon profile and restraint are unknown.

The truck midspan influence function is evaluated for R09 truck spacings
and directions. Axle crossing events and stationary points are considered
for each sampled spacing. The truck receives 33% dynamic allowance.
The live-load proxy is the larger of the truck alone and 25% of the truck
plus the full-span lane load. Trial equal-deflection shares are one or two
lanes divided by five girders. No separate multiple-presence factor is
applied. The actual number of design lanes and applicable criteria remain
unconfirmed. The model reports midspan displacement, which may differ
from the maximum anywhere along the span.

## Selected results

At 32 GPa and two trial lanes

| Span | Permanent net midspan movement | Live midspan proxy | Illustrative L/800 |
| --- | ---: | ---: | ---: |
| 15 m | -7.30 mm | 1.69 mm | 18.75 mm |
| 20 m | -5.19 mm | 4.36 mm | 25.00 mm |
| 25 m | 7.54 mm | 8.86 mm | 31.25 mm |
| 30 m | 38.39 mm | 15.65 mm | 37.50 mm |

The permanent net is an immediate elastic estimate, not a final camber
prediction. The L/800 value is an illustrative comparator for live-load
movement only. It is not applied to permanent movement. Whether an
optional deflection criterion is adopted is for the owner and governing
design requirements to establish. No pass/fail conclusion is made.

For the 20 m, 32 GPa case, transfer net movement is -17.11 mm and
wet-deck net movement is -10.65 mm. The service permanent estimate
includes the assumed loss and superimposed dead load.

## References and limitations

- [FHWA Structural Design with UHPC Workshop Manual](https://www.fhwa.dot.gov/resourcecenter/teams/structures-geotechnical-hydraulics/Structural_Design_UHPC_Workshop_Manual.pdf#page=138), live-load deflection discussion. It illustrates the optional AASHTO comparison and lane-to-girder distribution approach. Its UHPC material properties are not used here.
- [FHWA prestressed girder example](https://www.fhwa.dot.gov/bridge/lrfd/pscus056.cfm), background on conventional beam deflection and camber calculations.
- [AASHTO LRFD Bridge Design Specifications, 10th edition](https://store.transportation.org/Item/PublicationDetail?ID=5377), proposed reference. Confirm governing edition, amendments and local requirements.

The calculation excludes creep, shrinkage, time-dependent prestress loss,
cracking, temperature, support movement, construction tolerances and
other serviceability checks. It does not verify full-span maximum
deflection, actual transverse behaviour or code compliance. Obtain actual
material properties, tendon profile, construction sequence and owner
criteria for independent review by the responsible bridge engineer.

## Reproduce

From this directory, using Python 3 with no external packages

    python -B -m unittest -v
    python -B deflection_screen.py

The script imports the R09 vehicle model and R10 section properties and
inputs. It writes deflection_screen_results.csv with 24 cases. Five unit
tests check the elastic formulas, sampled truck bounds, stage sums,
modulus and lane scaling, and invalid inputs.
