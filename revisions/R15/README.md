# R15 — Concrete strength-based properties and response

**Preliminary code-informed screening. Concrete strengths are trial inputs.**

## Concrete properties

R10 assumed 45 MPa girder service strength, 35 MPa girder strength at
transfer and 35 MPa slab strength. These values are not specified or
approved by the design code. R15 uses them to estimate elastic moduli.

The historical AASHTO expression documented in the FHWA Lightweight
Concrete Bridge Design Primer is

    Ec = 120000 K1 wc^2.0 (f'c)^0.33

Here Ec and f'c are in ksi and wc is in kcf. The script converts SI inputs
to those units and returns Ec in GPa. The historical equation and its
applicability are documented in [FHWA HIF-19-067](https://www.fhwa.dot.gov/bridge/concrete/hif19067_Nov2021.pdf#page=88).
The proposed governing reference is AASHTO LRFD 10th edition, Section 5.
Its current wording, limits and errata must be checked against an
authorised copy before design use.

R15 assumes K1 = 1.0 and a unit weight of 24 kN/m³. The latter is also
used to recalculate trial girder and wet-slab weights. This differs from
R10's 25 kN/m³ weight assumption. Earlier revisions remain unchanged.
Measured modulus and aggregate information are unavailable.

| Property | Trial strength | Estimated modulus |
| --- | ---: | ---: |
| Girder at transfer | 35 MPa | 33.01 GPa |
| Girder in service | 45 MPa | 35.87 GPa |
| Slab | 35 MPa | 33.01 GPa |

The slab-to-girder modulus ratio is approximately 0.9204. The revised
trial girder and wet-slab line loads are 10.8 and 7.2 kN/m respectively.
The code does not determine the required specified strength from these
values alone. Transfer and service stresses, strength, durability,
constructability and owner requirements must be checked.

## Updated screening

R15 reruns R14's 36 loss and creep scenarios with the revised stiffness
and weights. For the 20 m span, 20% assumed loss and middle creep
scenario, immediate permanent movement is -4.65 mm and the long-term
proxy is -16.05 mm. Negative means upward. The two-lane immediate
live-load midspan proxy is 4.00 mm.

These are idealised calculations. R14's creep and loss assumptions remain
unverified and are not a time-step prediction. R13's lane distribution
and other limitations still apply. No stress-limit, strength or final
serviceability acceptance is established.

## Compression-only strength screening

The historical [FHWA prestressed girder example](https://www.fhwa.dot.gov/Bridge/lrfd/pscus056.cfm)
uses a 0.60 f'ci transfer compression limit and 0.45 f'c permanent
and 0.60 f'c all-load service compression limits for its stated
conditions. R15 adopts these as historical screening assumptions for a
solid, fully prestressed girder, with the applicable web factor assumed
to be 1.0. The example cites the earlier Article 5.9.4 tables. The
applicability and numbering in the proposed 10th edition must be verified.

The screen takes the greater positive compression of the top and bottom
girder fibres at midspan. It divides transfer compression by 0.60 and
takes the larger of permanent compression / 0.45 and service compression /
0.60 to obtain compression-only strength indicators. It uses R10's
staged stress model with the revised weights, modulus ratio and 20%
assumed prestress loss. It tests 25%, 35% and 45% assumed live shares.

For the 20 m, 35% share case, the compression-only indicators are
20.24 MPa at transfer and 12.22 MPa in service. They do not establish
minimum specified concrete strengths. Tension, other sections and
stages, load combinations, flexural and shear resistance, durability
and detailing may govern. No code acceptance is claimed.

## Reproduce

From this directory, using Python 3

    python -B -m unittest -v
    python -B concrete_strength_screen.py

The script imports R10, R13 and R14 code and writes
strength_based_sensitivity.csv and compression_screen.csv. Five tests cover
units, strength scaling, compression arithmetic, material consistency and range guards.
