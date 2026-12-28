# Maraval WTP Access Bridge R25

## Research question

How does a simple model of selective strand debonding change the R24 elastic transfer and wet-deck stress envelope? The study retains the R22 straight 18-strand layout and the R24 trial section. It does not calculate local end-zone bursting or splitting stresses.

## Method

The 25 m simply supported beam is idealised with the bearing at the member end. Compression is positive. Each strand carries an equal share of the trial horizontal prestress force. Its contribution increases linearly from zero at the assumed start of bond to its full value over the assumed transfer length. Delayed strands have the same symmetric delay at both ends. The model uses the sum of active force and its eccentric moment in the R24 elastic stress equation. Extrema are evaluated on each piecewise polynomial interval over the half-span, including all ramp breakpoints. Wet-deck loading uses the same bare section and transfer ramp.

The search uses symmetric strand pairs within each of the two R22 rows. It tests 0, 2, 4, 6 or 8 delayed strands in the upper row and 0, 2, 4, 6, 8 or 10 in the lower row. Nonzero delays are 0.25, 0.5, 1.0 and 1.5 m. The fully bonded case is included once. The outermost pairs are selected first for reproducibility. Their transverse positions do not affect this one-dimensional model.

The force is 3,200 or 3,600 kN, transfer length 0.6, 1.2 or 1.5 m, and self weight 11.25 or 12.24 kN/m, as in R24. The latter weight uses the trial section area and 24 kN/m³. Trial targets are zero tension and compression no greater than 0.6 × 35 MPa. The targets are study assumptions and are not verified governing code limits.

## Results

The study evaluates 117 schedules and 1,404 stress cases. The fully bonded baseline has 2.555391 MPa worst tension and 15.893049 MPa worst compression. Several schedules tie at 1.678630 MPa worst tension and 15.087418 MPa worst compression. One example delays eight lower-row strands by 1.5 m. Its worst tension occurs at 2.1 m in the transfer-stage top fibre, under the 3,600 kN, 0.6 m, 11.25 kN/m scenario. The tension reduction is approximately 34.3%. No schedule achieves zero tension across all scenarios.

The peak aggregate force gradient is a one-dimensional proxy in kN/m, not a concrete stress or a bursting reinforcement demand. For the eight-strand example its maximum across the trial scenarios is 3,333.33 kN/m, versus 6,000 kN/m for the fully bonded baseline. Overlapping ramps can give the same peak gradient as the baseline. The ranking does not establish that any schedule is permissible or preferable in practice.

## Limitations

This model omits local bond behaviour, splitting and bursting, end-block reinforcement, strand development and anchorage, shear capacity, service and ultimate checks, losses, fabrication limits and applicable code restrictions on debonding. It does not capture bearing geometry or overhang, staged release, friction, unequal strand forces or nonuniform transfer. Beam theory is especially limited near the end zone. Obtain surveyed geometry, certified material properties, the governing standard and an independently reviewed end-zone and development design before any design use.

## Technical context

FHWA, *Modified Compression Field Theory (MCFT) for Shear Load Rating – Pretensioned Example*, discusses anchorage distress and splitting and bursting in pretensioned members. Its US rating provisions are background context and are not adopted as the governing requirements for Maraval.

https://www.fhwa.dot.gov/resourcecenter/teams/structures-geotechnical-hydraulics/MCFT_for_Load_Rating_Examples.pdf

## Reproduce

From `research/R25`, with Python 3.10 or later and the R24 and R22 folders present

```bash
python -B debond_screen.py
python -B draw_comparison.py
python -B -m unittest discover -s . -p "test_*.py" -v
```

The scripts use the R24 section and polynomial utilities and the R22 trial inputs. `schedule_summary.csv` gives the envelopes, `stress_cases.csv` the individual cases, `strand_schedule.csv` the strand delays, and `force_profiles.csv` the selected force traces. `transfer_comparison.svg` illustrates the top-fibre stress for one scenario with 3,600 kN, a 0.6 m transfer length and 12.24 kN/m self weight.
