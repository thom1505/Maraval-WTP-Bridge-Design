# Maraval WTP Access Bridge R24

## Purpose

This research screen compares alternative 18-strand arrangements with the R22 straight layout. The generated layouts keep strand centres within a conservative rectangular bottom-flange band throughout a common vertical profile. The study compares the geometry with elastic stresses during transfer and wet-deck loading. It is not an approved bridge design.

## Inputs and assumptions

- Span 25 m, trial girder depth 1.60 m. Other dimensions come from `../R22/revisions/R10/trial_inputs.json`. The R22 straight baseline comes from `../R22/revisions/R22/layout_18_coordinates.csv`.
- Generated layouts have either two rows of nine or three rows of six strands. Horizontal pitches are 40 or 50 mm. Row heights above the bottom-flange top range from 60 to 190 mm in 10 mm increments. At both ends and at midspan, centres must be within the bottom-flange band with 50 mm trial cover plus the 7.6 mm strand radius. The monotone profile and fixed transverse coordinates keep the path within that band. The minimum trial clear spacing in each section is 20 mm.
- Common end rise is 0, 25, 50, 75, 100, 150 or 200 mm, with straight, linear, parabolic or harped shapes as applicable. No transverse fan-out is modelled. The R22 baseline is included separately.
- Trial horizontal prestress force is 3,200 or 3,600 kN. A symmetric linear transfer ramp is assumed over 0.6, 1.2 or 1.5 m. The girder weight is either the legacy 11.25 kN/m or 12.24 kN/m from the trial 0.51 m² section and 24 kN/m³. Wet-deck weight is taken from R10.
- Compression is positive. Stress is P/A + [P(y_s - y_bar) - M](y - y_bar)/I on the bare girder. The strand centroid follows the common profile. M = wx(L-x)/2. The calculation uses piecewise polynomial extrema on the symmetric half-span, including transfer-ramp and profile breakpoints. The wet stage uses the same transfer ramp and bare section. The trial compression threshold is 0.6 times the assumed 35 MPa transfer strength, and the tension target is zero.
- Ranking uses worst tension across the trial scenarios, after prioritising the compression target. It is a ranking of the enumerated cases only. Repeated layouts with different pitches have identical stresses in this one-dimensional model.

## Results

The screen contains 565 layouts and 6,780 stress cases. No layout meets both the zero-tension and compression targets across all scenarios. The R22 straight baseline has 2.555391 MPa worst tension and 15.893049 MPa worst compression. The 50 mm linear-rise example `2x9_p40_h110-150_linear_50` has 2.598634 MPa worst tension and 15.932784 MPa worst compression. These maxima are scenario envelopes. They need not occur in the same scenario.

## Limitations

The model omits transfer-zone splitting and bursting, deviator forces, vertical prestress components, friction, losses along the path, anchorage and development, construction tolerances, end-face cover, 3D spacing, minimum bend radii and fabrication constraints. The sectional cover check assumes a sharp-cornered idealised flange. No service, ultimate, fatigue, shear, code compliance or constructibility conclusion follows from this screen. Confirm the governing standard, actual geometry, loads, materials and prestress process with a qualified bridge engineer.

## Reproduce

From `research/R24`, with Python 3.10 or later

```bash
python -B layout_transfer.py
python -B draw_stress.py
python -B -m unittest discover -s . -p "test_*.py" -v
```

`layout_summary.csv` gives the scenario envelopes by layout. `stress_cases.csv` gives each scenario and its governing stress locations. `strand_coordinates.csv` gives the midspan and end coordinates. `transfer_stress.svg` illustrates the top-fibre transfer stress over the first 2 m for one scenario. The illustration uses 3,600 kN, a 0.6 m ramp and 12.24 kN/m girder weight.
