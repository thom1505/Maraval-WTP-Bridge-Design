# Maraval WTP bridge — R14 long-term camber and loss sensitivity

**Conceptual sensitivity only. This is not a time-step analysis or a prediction of final camber.**

## Scope

R14 extends R13's staged elastic midspan calculation with assumed creep
amplification and post-transfer prestress loss. It considers 15, 20, 25 and
30 m trial spans, three assumed loss fractions and three paired creep
scenarios, for 36 cases. The service modulus is fixed at 32 GPa and
the transfer modulus at 28 GPa, as in the R13 reference scenario.

## Assumptions and method

Downward displacement is positive. The R13 components are grouped into
pre-composite prestress, girder weight and wet-deck weight, and
post-composite prestress-loss and superimposed dead-load increments.

For this sensitivity exercise, the first group is multiplied by
1 + phi_pre and the second by 1 + phi_post. The paired trial values are

| Scenario | phi_pre | phi_post |
| --- | ---: | ---: |
| Lower | 0.8 | 0.3 |
| Middle | 1.5 | 0.6 |
| Upper | 2.2 | 0.9 |

These coefficients are assumed effective creep amplifications. They are
not calculated from site conditions or assigned to a specific age.
All pre-composite components share one coefficient despite their
different actual loading ages. All loss is idealised as occurring at
composite hardening, as an incremental moment on the composite section.
This simplified superposition does not model stress redistribution,
creep interaction with changing prestress, or differential shrinkage.

Loss fractions of 10%, 20% and 30% are applied to the R10 assumed
3,200 kN transfer force. Equivalent strand stress loss uses the R10
trial area of 2,400 mm². These are scenarios, not code-calculated
losses. Initial elastic shortening before the stated transfer force
is not separately calculated.

A separate first-order diagnostic estimates the scale of creep-related
strand stress change as (Ep / Eci) times positive concrete compression
at the strand at midspan times phi_pre. It assumes Ep = 195 GPa and
uses transfer stress after girder self-weight. It neglects changing
stress, compatibility feedback and later loads. It is not added to
the assumed total loss or used to validate it.

## Selected 20 m results

| Assumed post-transfer loss | Effective force | Equivalent strand stress loss |
| --- | ---: | ---: |
| 10% | 2,880 kN | 133.33 MPa |
| 20% | 2,560 kN | 266.67 MPa |
| 30% | 2,240 kN | 400.00 MPa |

At 20% assumed loss, the middle creep scenario gives approximately
-17.88 mm net permanent midspan movement, compared with -5.18 mm
immediate elastic movement under the same assumptions. Negative values
indicate upward movement. The lower and upper creep scenarios give
approximately -12.06 and -23.69 mm respectively. These are conditional
outputs and are not a forecast or a bound on actual behaviour.

## References and limitations

- [FHWA Federal Lands structural design guidance](https://flh.fhwa.dot.gov/resources/design/pddm/Chapter_10.pdf#page=60) discusses prestressed-girder camber and presents PCI-based multipliers. R14 does not implement those multipliers.
- [FHWA prestressed girder design example](https://www.fhwa.dot.gov/bridge/lrfd/pscus054.cfm) describes elastic shortening, creep, shrinkage and relaxation losses and their interaction. Its procedures are not implemented here.
- [AASHTO LRFD Bridge Design Specifications, 10th edition](https://store.transportation.org/Item/PublicationDetail?ID=5377) remains the proposed reference. Confirm governing edition, local requirements and errata.

A design-level assessment needs concrete properties and age at transfer
and loading, humidity, curing, member size, tendon profile and steel
relaxation data, construction schedule and measured or justified creep
and shrinkage models. Check differential deck shrinkage, time-dependent
stress redistribution, prestress losses and camber against the governing
procedure with the responsible bridge engineer. No construction camber,
haunch setting or serviceability acceptance is established.

## Reproduce

From this directory, using Python 3 and no external packages

    python -B -m unittest -v
    python -B long_term_screen.py

The script imports the R13 elastic model and reads R10 and R13 inputs.
It writes long_term_sensitivity.csv. Five tests check component sums,
loss conversion, the zero-creep R13 baseline, sensitivity and invalid inputs.
