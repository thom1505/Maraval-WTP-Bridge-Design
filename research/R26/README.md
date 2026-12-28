# Maraval WTP Access Bridge R26

## Scope

R26 extends the R25 selective-debonding study with a historical development-length comparison and an illustrative end-zone reinforcement benchmark. Neither calculation establishes the governing Trinidad and Tobago design requirements or an approved reinforcement arrangement.

## Development length

The historical FHWA worked example, Design Step 5.5.2, uses a transfer length of 60 strand diameters and a development expression of the form `ld = κ (fps − 2/3 fpe) db` in its US customary convention. The example uses κ = 1.6 for fully bonded and 2.0 for partially debonded strands. The script converts stresses to ksi before applying that expression, then converts the length to metres. The numerical coefficient is tied to the example's units. The source is listed below.

Trial assumptions are 15.2 mm diameter, 140 mm² per strand, 18 strands, 3,200 or 3,600 kN transfer force, and 20% loss to estimate effective force. The assumed nominal strand stress is varied over 1,600, 1,750 and 1,860 MPa. These values are not certified material properties or a strain-compatible calculation of nominal stress at every section.

Available bond length is the distance from the assumed girder end to the evaluation station less the strand's R25 delay, bounded below by zero. Two interpretations are compared. The first applies κ = 2.0 to delayed strands and 1.6 to the others. The second applies κ = 2.0 to all strands in any schedule containing delayed strands. Neither interpretation is asserted to be governing. The counts are binary comparisons with full-length thresholds. They do not quantify partial strand resistance or prove flexural or shear capacity.

For 3,600 kN, 20% loss and fps = 1,750 MPa, the historical lengths are 3.485 m for κ = 1.6 and 4.357 m for κ = 2.0. With eight strands delayed 1.5 m, the latter threshold is reached at 5.857 m from the assumed end. At 4 m the first interpretation counts 10 of 18 strands meeting full development length, while the second counts none. These are conditional geometry comparisons.

## End-zone benchmark

The same historical FHWA example compares vertical reinforcement resistance with 4% of prestressing force at transfer, using a steel stress capped at 20 ksi and counting reinforcement within h/4 of the end. R26 reproduces this arithmetic only as a benchmark with the trial forces, h = 1.60 m, and steel stresses of 100, 120 and 137.895 MPa. At 3,600 kN and the historical stress cap, the arithmetic area is approximately 1,044 mm² within 0.4 m. This is not a bar schedule or a verified required area. The actual transfer force and applicable rules must be established independently.

## Limitations and review

The actual bearing offset, girder end geometry, transverse reinforcement, anchorage, splitting and bursting behaviour, confinement, debonding limits, shear and development at critical sections are unverified. The historical example is not a substitute for the adopted standard and edition. A qualified bridge engineer should establish the applicable requirements, check the full load path and detailing, and review the analysis before design use.

## Source

Federal Highway Administration, *Comprehensive Design Example for Prestressed Concrete Girder Superstructure with Commentary*, Design Steps 5.5.2 and 5.7.4. Historical US example.

https://www.fhwa.dot.gov/Bridge/lrfd/fhwanhi04043.pdf

## Reproduce

From `research/R26`, with the R25 folder available

```bash
python -B development_benchmark.py
python -B draw_development.py
python -B -m unittest discover -s . -p "test_*.py" -v
```

`length_sensitivity.csv` contains the length scenarios. `station_summary.csv` and `group_detail.csv` give the station and group comparisons. `end_zone_benchmark.csv` contains the historical arithmetic. The SVG compares two schedules under one scenario.
