# Maraval WTP bridge — R11 shear demand screen

**Conceptual screening only. No shear resistance or code compliance has been established.**

## Scope

R11 extends R10's support reaction comparison to interior sections 0.5, 1.0
and 1.5 m from the left bearing centreline. These are trial locations, not
verified code-defined critical sections. The simply supported spans are
15, 20, 25 and 30 m. The assumed live-load shares of 25%, 35% and 45% are
retained from R10. They are not verified distribution factors.

## Method

The signed shear from a point load P at position a, for a section at x on a
span L, is P times ((L-a)/L - 1) for a < x and P times (L-a)/L for a > x.
Loads outside the span contribute zero. Both limits are evaluated when an
axle crosses the section. Vehicle translations at supports and at the section
are tested, including partial vehicle entry and exit. The R09 truck spacing
grid and both directions are used, together with the tandem. The maximum
and minimum are over the tested vehicle configurations and translations.

The lane load is applied over the full span, with signed shear w(L/2-x).
This reproduces the R09 full-span lane assumption. It does not optimize
patterned lane loading for each sign and may understate the governing demand.
R09's 33% vehicle dynamic allowance and 1.20 single-lane presence multiplier
are applied once. The assumed girder share is then applied to live effects.
The illustrative factored shear is 1.25 DC + 1.50 DW + 1.75 (LL+IM),
using R10 permanent loads and factors. DC includes girder, slab and barriers;
DW is surfacing. Other loads and combinations are excluded.

## Selected results

At a section 1.0 m from the left bearing and an assumed 35% live share

| Trial span | Maximum live shear with IM and presence | Maximum factored shear |
| --- | ---: | ---: |
| 15 m | 158.55 kN | 471.28 kN |
| 20 m | 179.82 kN | 583.05 kN |
| 25 m | 196.50 kN | 686.80 kN |
| 30 m | 210.90 kN | 786.53 kN |

For the 20 m span at 1.0 m, the maximum factored shear is 493.14, 583.05
and 672.96 kN for the 25%, 35% and 45% shares respectively. These values
are separate envelopes, not a simultaneous load case with R10's peak moment.

## Reference and limits

The proposed design reference is [AASHTO LRFD Bridge Design Specifications,
10th edition](https://store.transportation.org/Item/PublicationDetail?ID=5377),
Sections 3 and 5. Confirm local adoption, applicable amendments and the
owner's design criteria. This screen does not implement the Section 5 shear
resistance procedure. The actual critical section, web geometry, tendon
profile, prestress contribution, stirrups, torsion and detailing remain
unverified. The full-span lane assumption, one-lane model, transverse load
shares and all other applicable load combinations require review.

No shear capacity, demand/capacity ratio, reinforcement schedule or safety
finding is produced. Obtain the actual bearing dimensions, girder section,
strand and stirrup layout, and load-distribution analysis before a qualified
bridge engineer performs the code checks.

## Reproduce

From this directory, using Python 3 with no external packages

    python -B -m unittest -v
    python -B shear_screen.py

The script imports the R09 vehicle model and reads R10 trial_inputs.json.
It writes shear_screen_results.csv with 36 cases. Tests cover point-load
limits, symmetry, the R09 support limit, sampled translations and factoring.
The tests check numerical consistency within the assumptions only.
