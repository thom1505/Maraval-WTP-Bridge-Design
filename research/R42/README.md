# R42 — Longitudinal moment and conditional shear screening

**Preliminary research only. No construction design, reinforcement schedule or code compliance is established.**

## Moment envelope

The R42 moment calculation samples 201 stations per simple span. At each station it uses the R09 moving-load influence calculation with the assumed HL-93 lane, truck or tandem, dynamic allowance and single-lane presence factor. The R32 live shares remain assumed, not calculated transverse distribution factors. The factored permanent loads and factors are inherited trial values. The reported maximum is a sampled maximum, not an exact continuous envelope. The R41 resistance is held constant along the member, although development and transfer can reduce resistance near supports.

## Shear sensitivity

The historical sectional form illustrated by FHWA is used with vertical stirrups. The screen credits no concrete shear contribution or vertical prestress component. The assumed crack angles are not derived from a modified compression field theory analysis. The input demand is the R32 factored support reaction proxy, not a verified critical-section shear demand. The web width, effective shear depth, steel yield strength, two-leg 12 mm area and resistance factor are all trial inputs.

The calculation takes the lesser of the assumed stirrup contribution and the concrete compression cap, then applies the trial resistance factor. It does not check minimum steel, maximum spacing, anchorage, longitudinal force, horizontal shear, transfer, fatigue or detailing. Omitting concrete credit does not make the result a verified conservative design. A qualified engineer must establish the governing section, demands, code edition and detailing.

For the 15 m / 45% case at an assumed 45° angle, the 150 mm spacing scenario gives a factored screen of about 631 kN against a 594 kN support proxy. At 200 mm the screen is about 473 kN. These are hypothetical comparisons and must not be used as a reinforcement schedule.

## Files and reproduction

- [Moment summaries](moment_envelope.csv)
- [144 conditional shear comparisons](shear_sensitivity.csv)
- [Structural plots](structural_screens.svg)
- [Moment code](moment_envelope.py) and [shear code](shear_screen.py)

Run `python moment_envelope.py`, `python shear_screen.py` and `python -m unittest test_moment_envelope.py test_shear_screen.py`. Install matplotlib and run `python build_figures.py` to recreate the plot. The scripts read the R22 archive, R32 trial table and R41 results.

## References

- [FHWA historical prestressed girder design example, shear](https://www.fhwa.dot.gov/bridge/lrfd/pscus057.cfm)
- [FHWA MCFT shear load-rating example](https://www.fhwa.dot.gov/resourcecenter/teams/structures-geotechnical-hydraulics/MCFT_for_Load_Rating_Examples.pdf)

These references explain the method. The applicable project design standard and edition remain subject to owner approval.
