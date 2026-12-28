# Maraval WTP Access Bridge R23

## Scope

R23 screens the sectional geometry of the R22 18-strand midspan layout when all strand centres are translated upward along idealised R20-style profiles. It uses the 25 m span and 1.60 m trial girder depth from R22. The section widths and thicknesses come from the R10 input file, with the trial depth explicitly overridden. This is a geometry research check only.

## Inputs and method

- `../R22/revisions/R10/trial_inputs.json` supplies the idealised I-section widths and flange thicknesses.
- `../R22/revisions/R22/layout_18_coordinates.csv` supplies the 18 midspan strand centres.
- Trial diameter is 15.2 mm, target sectional cover is 50 mm and clear spacing is 20 mm, following the R22 assumptions.
- The profile shapes follow the R20 straight, linear, parabolic and harped rise functions. The raised cases use 0.10, 0.20 and 0.30 m end rise. All strands share the same vertical translation and retain their transverse coordinates.
- The signed distance from each strand centre to the polygon boundary is positive inside and negative outside. Subtracting the nominal strand radius gives the signed sectional clearance metric. A negative value is a diagnostic, not physical concrete cover.
- Each half-span is sampled at 501 stations, including the end and midspan. Symmetry is assumed. The first passing station is the first sampled station at which all 18 strands meet the trial cover target within a numerical tolerance of 0.0000001 mm. No continuous-envelope proof is claimed.
- The section is an idealised sharp-cornered bare I-section. The screen excludes end-face cover, longitudinal strand surface distances, 3D spacing, curvature, tolerances, ducts, transfer and development, stresses and detailing.

## Results

The straight translation baseline has a minimum sectional cover of 50 mm and a minimum same-section clear spacing of 24.8 mm. For a 200 mm uniform rise at the idealised end station, 10 centres lie outside the section and all 18 fail the trial sectional-cover target. The minimum signed sectional metric is -110 mm. The 100 and 300 mm rise cases also have outside centres. These results apply to the fixed transverse layout and common vertical shift tested here.

The R20 centroid screen and the R22 midspan packing screen do not establish a feasible longitudinal strand layout. Alternative profiles, strand redistribution, section changes or other prestress arrangements require separate geometric and structural assessment. A straight profile passing this sectional check does not establish acceptable transfer stresses or a viable design.

## Reproduce

From `research/R23` in the repository, run

```bash
python -B profile_clearance.py
python -B draw_sections.py
python -B -m unittest discover -s . -p "test_*.py" -v
```

Python 3.10 or newer is sufficient. The scripts accept `--inputs`, `--layout` and `--out` overrides.

## Outputs

- `profile_summary.csv` contains the ten case summaries.
- `station_samples.csv` contains the 5,010 sampled half-span sections.
- `end_sections.csv` contains the end-station results for all strands and cases.
- `straight_section.svg` and `raised_200mm_section.svg` show cropped trial sections.
- `profile_clearance.py`, `draw_sections.py` and `test_profile_clearance.py` contain the methods and tests.

## Research paper note

The R23 geometry screen tests compatibility between two earlier idealisations. Translating the R22 midspan strand coordinates upward as a rigid group causes some centres to leave the idealised I-section in the raised-end scenarios. This motivates explicit strand-path and end-zone detailing before coupling the selected geometry to the R20 transfer-stress and R22 resistance calculations. The screen does not assess the feasibility of alternative arrangements.
