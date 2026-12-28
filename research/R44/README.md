# R44 — Moving-load equilibrium cross-check

## Scope

This is a numerical cross-check of the R09 trial simple-span bending moment envelope. It uses an independently written reaction-and-cut equilibrium calculation. It checks 201 equally spaced cuts for each of the 15, 20 and 25 m trial spans. The cuts are sampled; the comparison does not prove a global maximum between cuts.

## Method

For each cut, the solver evaluates the left reaction and subtracts the moments of loads to the left of the cut. The truck is examined in both directions. Its rear spacing varies continuously from 14 to 30 ft. For a fixed cut, the moment is piecewise linear in translation and rear spacing. Candidate vertices occur where axle entry, cut or exit events intersect, or at the spacing limits. The tandem is checked at translation events. The full-span uniform lane load is integrated separately.

Trial inputs are 8/32/32 kip truck axles, a 25/25 kip tandem at 4 ft, 0.64 kip/ft lane load, 33% dynamic allowance on the vehicle only, and a 1.2 multiple-presence factor. These are inherited R09 assumptions. No additional lane or transverse distribution is modelled.

## Reproduce

From the repository root, run:

    python research/R44/equilibrium_check.py
    python -m unittest discover -s research/R44 -v

The script reads the R09 implementation at research/R22/revisions/R09/hl93_screen.py and writes station_comparison.csv and verification_summary.csv. The test threshold of 1e-7 kN m is a numerical regression tolerance, not an engineering acceptance limit. The tests include a single point load, support and off-span cases, symmetry, load-factor separation and the R09 comparison.

## Interpretation and limits

Agreement checks the two implementations under shared assumptions. It does not establish the governing code edition, actual bridge loads, girder distribution, site hydraulics, scour, foundation capacity, detailing, or construction safety. A qualified bridge engineer must verify the design basis and site-specific evidence before any construction use.

Background: FHWA, *LRFD for Highway Bridge Superstructures*, https://www.fhwa.dot.gov/bridge/pubs/hif18046.pdf . The applicable local authority and project design criteria remain to be confirmed.
