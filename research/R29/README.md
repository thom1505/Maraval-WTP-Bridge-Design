# Maraval WTP Access Bridge R29

## Scope

R29 explores the arithmetic of a historical research model for horizontal shear at the web-to-bottom-flange interface. It is a conditional nominal-resistance sensitivity study. It does not establish design resistance, demand, code compliance or a reinforcement layout.

## Method

Hovell et al., report 0-5831-2, Equation 7-14, gives a shear-friction-based expression using cohesion, friction, crossing steel, a prestress-transfer deduction and a shape factor. The report also gives two upper limits. This screen implements that expression with its historical coefficients for a monolithically cast, normal-weight I-beam as an assumption. The report limits the steel stress to 60 ksi. The expression and its applicability have not been confirmed as governing for Maraval.

The implementation converts the historical coefficients to MPa. It uses the R22 trial web width and concrete strength. Hypothetical interface lengths are 0.9144 and 3 m, and assumed crossing steel densities range from 0 to 4,000 mm²/m. Assumed steel stresses are 400 MPa and 60 ksi. The force allocated to each entire trial region is varied independently from 0 to 2,880 kN. These allocations are hypothetical and are not a verified transfer-force distribution. The area is web width times trial length. Uniform, fully anchored crossing steel is assumed for the arithmetic.

When the residual steel term is negative, the script retains the raw arithmetic for inspection and leaves the conditional nominal result blank. The calculation applies the two caps to the remaining cases. No design resistance factor is applied. The reference method requires consideration of changes in geometry and reinforcement along the interface. The trial lengths here are alternatives, not a verified critical length.

## Verification and limitations

The automated test reproduces the raw 482 kip and capped 378 kip values of the first region in the report's Tx28-I-D example, using the reported inputs. The 140 trial cases include 16 excluded for negative residual steel force. The source example is an arithmetic check only.

R27 does not establish anchored crossing steel. R28's elastic flow is not the factored demand used by this method. No demand-to-capacity ratio is calculated. Actual load combinations, critical length, prestress transfer, interface condition, reinforcement anchorage, material properties and governing requirements remain unverified. A qualified bridge engineer must assess the full force path and applicable provisions before design use.

## References

Hovell et al., *Structural Performance of Texas U-Beams at Prestress Transfer and Under Shear-Critical Loads*, 2013, Section 7.5.4 and example in Section 7.6.

https://library.ctr.utexas.edu/ctr-publications/wp-uploads/pubs/0-5831-2.pdf

FHWA, *Concrete Bridge Shear Load Rating Guide and Examples*, Section 4.7 and 5.2.8, discusses the research method and its context.

https://www.fhwa.dot.gov/bridge/loadrating/pubs/hif22025.pdf

## Reproduce

From `research/R29`, with the R22 trial input file present

```bash
python -B resistance_benchmark.py
python -B draw_resistance.py
python -B -m unittest discover -s . -p "test_*.py" -v
```

`resistance_cases.csv` contains the sensitivity results. The chart shows one assumed 0.9144 m region with 400 MPa crossing steel. See `assessment.md` for the provisional research grade.
