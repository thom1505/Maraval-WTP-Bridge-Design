# R48 — Transverse load distribution screening

**Trial model only. No girder or bridge is approved for construction.**

## Model

R32 assumed a 3.30 m deck, three girder axes at −1.20, 0 and +1.20 m, and 0.45 m overhangs. R48 represents the deck as a continuous, uniform-EI transverse beam on three rigid, bilateral vertical supports. The middle reaction is obtained by the force method using the simply supported outer-girder span. The outer reactions follow from force and moment equilibrium. A separate beam-stiffness implementation checks these reactions in the tests.

The model ignores girder deflection, torsion, longitudinal deck action, stiffness variation, cracking, support flexibility and actual wheel contact areas. It can produce negative reactions. The assumed supports and slab continuity require review. These reaction fractions are not AASHTO distribution factors.

The two wheel lines are 6 ft apart with equal loads. Their centre is allowed to move within a trial 1 ft setback from the physical deck edge. The 10 ft loaded strip is positioned within the trial deck. The actual curb, barriers, clear roadway and approved lane positioning are unknown. The setback and placement domains are assumptions. FHWA's refined-analysis manual describes typical wheel and lane-load placement and special overhang cases.

Wheel and lane placement extrema are found separately from piecewise polynomial influence functions. Their independent maxima are combined with the R09 longitudinal moment effects, 33% dynamic allowance on the vehicle and 1.2 presence factor. The resulting bound applies only to this idealized model and may combine placements that cannot occur together. It is not a bound on actual bridge response.

## Results

| Trial span | Edge equivalent live-share bound | Centre equivalent live-share bound | Edge Mu / historical phi Mn | Centre Mu / historical phi Mn |
| --- | --- | --- | --- | --- |
| 15 m | 49.0% | 36.9% | 0.474 | 0.398 |
| 20 m | 48.4% | 37.2% | 0.765 | 0.657 |
| 25 m | 47.8% | 37.5% | 1.101 | 0.964 |

The equivalent share is the independently combined live moment bound divided by the R09 global live moment. The illustrative factored moments use R32 interior-girder permanent loads for every girder, including the edges. The denominator is the historical R41 trial resistance. Edge dead loads and actual resistance require separate calculation. A ratio below one establishes no code compliance. The 25 m edge comparison exceeds one under these assumptions and needs review.

## Reproduce

    python research/R48/transverse_screen.py
    python -m unittest discover -s research/R48 -v
    python research/R48/build_figure.py

The code reads R09 and R41. Tests also compare the R32 45% baseline, force and moment equilibrium, symmetry, a separate beam stiffness solution and dense placement sweeps. Results are in `transverse_results.csv`.

## Next engineering decisions

Confirm usable carriageway, vehicle criteria, girder positions, deck continuity, barriers and utility loads. Develop a coordinated grillage or plate model with actual stiffness and load placement. Check edge and interior demands, uplift, deck bending and shear, bearings, fatigue and detailing with the responsible bridge engineer.

Reference: FHWA, *Manual for Refined Analysis in Bridge Design and Evaluation*, transverse placement discussion. https://www.fhwa.dot.gov/bridge/pubs/hif18046.pdf
