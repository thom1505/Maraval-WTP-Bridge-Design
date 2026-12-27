# Maraval WTP access bridge — R09 traffic-load screening

**Conceptual analysis only. Not for construction, procurement or design approval.**

## Reference and scope

The proposed reference is **AASHTO LRFD Bridge Design Specifications,
10th edition (2024), Section 3, Loads and Load Factors**. The owner and
responsible bridge engineer must confirm the governing standard, edition,
interims/errata, local requirements and design vehicles for Trinidad and Tobago.
This screen uses the basic HL-93 vehicle and lane model as described in FHWA
guidance. It does not establish compliance with the full AASHTO specification.

Official publication listing
https://store.transportation.org/Item/PublicationDetail?ID=5377

FHWA, Manual for Refined Analysis in Bridge Design and Evaluation, live-load
discussion and HL-93 illustration
https://www.fhwa.dot.gov/bridge/pubs/hif18046.pdf

FHWA, prestressed concrete girder design example, distribution factors
https://www.fhwa.dot.gov/bridge/lrfd/pscus051.cfm

## Model

Each trial span (15, 20, 25 and 30 m) is a simply supported longitudinal
whole-superstructure beam. These are assumed support spans. The hydraulic
clear opening and bearing-to-bearing span must be determined separately.
The R08 whole-deck dead line load of 116.6875 kN/m is held fixed for comparison.
Its component weights remain unverified.

One design lane is screened. The design truck uses 8, 32 and 32 kip axles,
with 14 ft first spacing and rear spacing sampled from 14 to 30 ft in 1 ft
increments. Both directions are considered. The alternative design tandem
uses two 25 kip axles 4 ft apart. A 0.64 kip/ft lane load is added to the
more adverse vehicle effect. The dynamic allowance of 33% applies to vehicle
effects only. Results show both the effects without multiple presence and
a separate 1.2 multiplier for one loaded lane. Do not apply this multiplier
again where a distribution factor already incorporates it.

The script uses analytical influence lines. At each section it tests axle
positions at the section and supports, including partial entry or exit.
Peak moment is sampled at 201 equally spaced sections. It is an approximation
to the continuous envelope. Support reactions are independently maximised.
Vehicle start is the leftmost axle coordinate, with the origin at the left
support. Vehicles can extend beyond the span. Live moment and reaction
maxima need not occur together.

## Run

From this folder, using Python 3 with no external packages

    python -B -m unittest -v
    python -B hl93_screen.py

The script rewrites hl93_global_effects.csv. Values use kN, m and kN m.
The CSV reports dead effects separately from live effects, with no strength
or service load combinations. The tests check influence ordinates,
equilibrium, axle totals, dynamic and presence factors, symmetry and the
R08 dead-load baseline.

## Limitations and next engineering checks

The screen does not determine lane count, transverse distribution, individual
girder forces or resistance. It excludes two or more loaded lanes, special
and permit vehicles, local wheel effects, braking, fatigue, wind, seismic,
thermal, hydraulic and construction actions. It does not check prestress,
flexure, shear, service stress, deflection, bearings, substructure, foundations
or scour. AASHTO load combinations and resistance factors have not been applied.

Confirm the bridge geometry, lane arrangement, local design vehicle requirements
and design basis with the owner. Obtain survey, geotechnical and hydraulic
inputs, then select actual girder sections and perform staged, distributed
analysis and applicable limit-state checks. A qualified bridge engineer
must review the design before it is issued.
