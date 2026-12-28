# Maraval WTP Access Bridge R22

R22 explores strain-compatible flexure, geometric strand packing and strain-dependent sectional shear for the 25 m research trial. It extends R21. These are conditional calculations and do not establish an approved bridge design.

## Reproduce

Use Python 3.10 or newer. Install dependencies with `python -m pip install -r requirements.txt`. Run `python -B verify_all.py` in the extracted folder. Open `index.html` for the local results viewer. Earlier revisions and their input files are retained under `revisions`.

## R22 methods and assumptions

The flexural model assumes bonded strands, plane sections, a slab-only compression zone, no mild longitudinal steel and no prestress redistribution. Trial strand stress follows a bilinear law with modulus 195,000 MPa, yield stress 0.90 times the assumed ultimate stress and a terminal strain of 0.035. The trial concrete law is parabolic to strain 0.002 and constant thereafter at 0.85 times slab strength. The limiting concrete strain is 0.003. The strand strain is fpe/Ep plus an assumed decompression strain plus the plane-section strain increment. Equilibrium is solved for concrete crushing or strand rupture, whichever is reached first. The 0.90 resistance factor is a trial multiplier only. A rupture-controlled result does not demonstrate acceptable ductility or a design resistance. No verified material curve or code-specific resistance factor is available.

The baseline uses 2,400 mm² of strand, fpu 1,860 MPa, 20% loss from 3,600 kN and decompression strain 0.0002. The 25 m midspan demand remains the R21 value. The sensitivity grid varies area, assumed ultimate stress, losses and decompression strain. The material-law sensitivity also varies terminal strain and yield fraction. Release and jacking stress limits and development lengths remain unchecked.

The geometric layout uses a 750 by 250 mm rectangular bottom flange, 15.2 mm diameter, 140 mm² assumed metal area per strand, 50 mm trial cover, 20 mm trial clear spacing and a 40 mm grid pitch. It searches symmetric rows near the target centroid. The coordinates describe the midspan section only. They do not establish confinement, fabrication, cover elsewhere, end-zone detailing, strand paths or a safe transfer process. The layout resistance table updates the centroid and area for each trial count.

The sectional shear screen uses the simplified strain-dependent beta and theta relationships described in the FHWA pretensioned example. The trial effective shear depth is 0.9 times the assumed effective flexural depth, measured from the bearing centre. Trial moment and shear use the same assumed live share at the section. The load search samples truck and tandem translations, including axle crossing limits. It combines concurrent moment and shear with a full lane load. A 128-subdivision check is provided for one scenario. This does not prove a continuous envelope.

The strain calculation assumes zero axial load and vertical prestress contribution, a trial fpo of 1,000 to 1,400 MPa and an effective tension-side concrete area of half the bare girder area for negative strain. The strain lower bound is -0.0004 and samples above 0.006 are excluded and counted. The minimum-transverse-reinforcement branch is assumed. The trial Av/s values do not establish that branch's applicability. The concrete coefficient is 0.083 in the MPa-mm form. Trial stirrup yield stress is 420 MPa and the resistance multiplier is 0.90. Anchorage, minimum steel, spacing, longitudinal reinforcement, interface shear, fatigue and other failure modes remain unchecked.

## Outputs

- `revisions/R22/flexure_sensitivity.csv` contains the flexural parameter grid.
- `revisions/R22/material_law_sensitivity.csv` varies the assumed strand law.
- `revisions/R22/layout_summary.csv` and `layout_18_coordinates.csv` contain the section geometry.
- `revisions/R22/layout_resistance.csv` uses each trial count and centroid.
- `revisions/R22/shear_sensitivity.csv` contains the conditional shear grid.
- `revisions/R22/shear_sampling_check.csv` records the sampling comparison.
- `revisions/R22/compatibility.py` and `test_compatibility.py` contain the model and tests.

## Technical context

FHWA, *Modified Compression Field Theory (MCFT) for Shear Load Rating – Pretensioned Example*, pp. 14–15, describes the strain-dependent relationships. This historical example does not establish the governing Trinidad and Tobago design requirements.

https://www.fhwa.dot.gov/resourcecenter/teams/structures-geotechnical-hydraulics/MCFT_for_Load_Rating_Examples.pdf

Confirm the governing standard and edition, surveyed geometry, actual loads and distribution, material certificates, prestress history, fabrication details and independent engineering review before design use.
