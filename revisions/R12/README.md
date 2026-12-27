# Maraval WTP bridge — R12 conditional stirrup sensitivity

**Preliminary sensitivity study only. No reinforcement design or code compliance is established.**

## Purpose

R12 translates R11's factored shear envelopes into hypothetical vertical
stirrup demand using a simplified truss relation. The actual girder,
reinforcement, effective shear depth, diagonal compression angle and concrete
contribution have not been verified.

## Method

The FHWA pretensioned shear example gives the vertical reinforcement term
as Vs = (Av fy dv cot(theta) / s) lambda_duct. This screen assumes
lambda_duct = 1 and Vp = 0. It rearranges the relation as

    Vs = max(0, Vu / phi - Vc - Vp)
    Av / s = 1000 Vs / (fy dv cot(theta))

Here Vu and Vs are in kN, fy is in MPa, and dv is in mm. Av/s is
in mm²/mm. The script reports mm²/m as well. The hypothetical spacing
is Av divided by Av/s for two vertical 12 mm legs. A blank spacing
means the assumed residual demand is zero. Minimum reinforcement may
still be required.

The assumed phi is 0.90, fy is 420 MPa and dv is 900 mm. These are
sensitivity inputs, not verified code parameters or project specifications.
The angles 30°, 40° and 45° are trial values. Vc is set to either zero
or 40% of Vu/phi solely to show sensitivity. Neither value is calculated
from the concrete section or strain state. No prestress shear component
is credited.

## Example

For the R11 20 m span, 1.0 m trial section and 35% assumed live share,
Vu = 583.05 kN. With theta = 45° and Vc = 0, the conditional Av/s is
approximately 1,714 mm²/m. The two-leg 12 mm demand-only spacing is
approximately 132 mm. With the hypothetical 40% concrete contribution,
the corresponding values are approximately 1,028 mm²/m and 220 mm.
These spacings are arithmetic outputs and must not be used as a bar schedule.

The 216 cases combine 36 R11 demands, three angles and two assumed
concrete fractions. R11 uses full-span lane loading and unverified
live-load shares. Its trial offsets are not verified critical sections.

## References and limitations

- [FHWA MCFT for Shear Load Rating — Pretensioned Example](https://highways.dot.gov/media/62171#page=55) illustrates the shear reinforcement relation. It is a load-rating example and does not establish this project's design requirements.
- [AASHTO LRFD Bridge Design Specifications, 10th edition](https://store.transportation.org/Item/PublicationDetail?ID=5377) remains the proposed reference. Confirm governing edition, errata and local requirements with the owner and responsible engineer.

A complete check needs the applicable shear procedure and coupled strain
and angle calculations, concrete and prestress contributions, maximum
nominal resistance, minimum reinforcement, spacing limits, longitudinal
reinforcement development, torsion and detailing. The critical section,
bearing geometry, tendon profile, actual stirrups and load distribution
must also be confirmed. Obtain qualified independent review before design
or construction use.

## Reproduce

From this directory, with Python 3 and no external packages

    python -B -m unittest -v
    python -B stirrup_screen.py

The script reads the R11 CSV and trial_inputs.json and writes
stirrup_sensitivity.csv. Four unit tests check equilibrium, units,
sensitivity, zero residual demand and invalid inputs.
