# Maraval WTP Access Bridge R28

## Scope

R28 estimates the resultant longitudinal force flow across the idealised web-to-bottom-flange interface using a one-dimensional elastic equilibrium model. It extends the R25 straight-strand schedules. The model cannot resolve local splitting, bursting, cracking or anchorage. It provides no verified interface resistance or design approval.

## Equilibrium model

Let compression be positive, y increase downward, P(x) be the active prestress force in the concrete, and S(x) = sum(P_i y_i) its first moment about the top. For bare-section area A, centroid ybar, inertia I, bottom-flange area Ab and first moment Qb about the section centroid,

```
Nb = P Ab/A + [S - P ybar - M] Qb/I
q = dNb/dx - dP/dx
```

Here Nb is the integrated longitudinal concrete compression in the bottom flange. The strand bond force acts on the flange, so it is subtracted in the flange free-body balance. Positive q acts on the flange in the direction of increasing x. M = wx(L-x)/2 for uniform load. The model assumes all strands are in the bottom flange, equal force per strand, a linear transfer ramp and symmetric delays. It ignores overhang, local stress concentrations, vertical prestress forces and other three-dimensional effects.

On each interval between transfer-ramp breakpoints q is linear. The script evaluates one-sided values at the breakpoints and integrates the signed and absolute flow. The displayed q/bw value is a nominal average across the assumed web width, not a validated local stress. Beam theory near the end may be inaccurate. No resistance is compared with demand.

## Trials and findings

The screen uses four R25 schedules, two forces (3,200 and 3,600 kN), three transfer lengths (0.6, 1.2 and 1.5 m), two self weights (11.25 and 12.24 kN/m), and transfer and wet stages. The wet stage adds the R10 trial wet-deck load. The end region is an illustrative 0–3 m interval.

For 3,600 kN, 0.6 m transfer length and 12.24 kN/m self weight at the wet stage, the peak absolute flow over 0–3 m is 1,557.39 kN/m for fully bonded strands and 970.75 kN/m for eight strands delayed 1.5 m. Both have 1,272.62 kN integrated absolute flow over this interval. The delay changes the distribution in this model. The peaks are one-sided limits at idealised ramp changes and are sensitive to the assumed transfer law.

## Technical context

FHWA, *Concrete Bridge Shear Load Rating Guide and Examples*, section 4.7, discusses horizontal shear at the web/bottom-flange junction. The equilibrium expression used here is a separate research model. It does not implement the FHWA resistance procedure or establish its applicability to Maraval.

https://www.fhwa.dot.gov/bridge/loadrating/pubs/hif22025.pdf

## Review and reproduction

Confirm the governing standard, actual bearing and end-block geometry, strand forces and release sequence, material properties, interface reinforcement and anchorage. A qualified bridge engineer must assess local force transfer, shear resistance and detailing before design use.

From `research/R28`, with the R22 and R25 folders available

```bash
python -B interface_flow.py
python -B draw_interface_flow.py
python -B -m unittest discover -s . -p "test_*.py" -v
```

`case_summary.csv` contains 96 cases, `flow_segments.csv` contains one-sided interval values and integrals, and `envelopes.csv` summarises each schedule and stage.
