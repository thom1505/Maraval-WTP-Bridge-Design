# Maraval WTP Access Bridge R27

## Scope

R27 screens conceptual straight vertical leg projections against the R22 trial section and strand coordinates. It adds a review register for the outstanding end-zone and development assessment. No reinforcement arrangement has been independently reviewed or approved.

## Method

The trial girder is 1,600 mm deep. Other section dimensions and 18 strand centres are read from R22. The screen uses a sharp-cornered section, a 50 mm assumed clear cover, 20 mm assumed clear separation and 15.2 mm strand diameter. The trial longitudinal stations range from 60 to 340 mm from the assumed end, within the R26 historical h/4 comparison zone of 400 mm.

Sixty conceptual combinations vary straight-leg placement, diameter (10, 12 or 16 mm) and number of two-leg projections (3 to 6). Two placements extend through the web, and three are short segments in the bottom flange. Each option is checked for minimum section cover, strand clearance, leg-to-leg clearance, longitudinal spacing and end-face cover. Segment-to-boundary distances are evaluated in the idealised section. The projection omits bends, hooks and connecting bars.

The separate historical benchmark assumes both vertical legs of each projection could be effective, with nominal circular area and assumed steel stress of 100, 120 or 137.895 MPa. It compares the resulting nominal force with 4% of the assumed 3,200 or 3,600 kN transfer force, following the R26 historical FHWA arithmetic. All anchorage flags remain false. The short flange segments cannot be credited as effective reinforcement without a verified force path and anchorage.

## Findings

Thirty-six of 60 conceptual options meet the assumed straight-segment geometric thresholds. The 24 web projections conflict with the trial strand locations or other geometric thresholds. For example, the 12 mm outer-web projection has a minimum strand clearance of approximately −12.6 mm. The 12 mm flange projection at 220 mm from the web centre has approximately 26.4 mm clear distance to the nearest strand. A negative value denotes overlap in the projection model. The flange segments have unverified anchorage and effectiveness.

The output contains 360 nominal force benchmark cases. Meeting an arithmetic area benchmark and the geometric screen does not establish adequate reinforcement, local stress resistance or code compliance. Actual bar shapes may clash even where straight segments do not.

## Required review

Use `review_register.csv` to track the missing inputs and review actions. Verify the governing standard, actual geometry, prestress force history, development and shear at critical sections, local force transfer, confinement, reinforcement anchorage and fabrication tolerances. The calculations do not determine bursting or splitting stresses. Obtain qualified independent bridge engineering review before design use.

## Reproduce

From `research/R27`, with the R22 folder present

```bash
python -B end_zone_geometry.py
python -B draw_geometry.py
python -B -m unittest discover -s . -p "test_*.py" -v
```

`geometry_screen.csv` records the geometry checks. `historical_benchmark.csv` records the separate nominal force comparisons. The SVG shows schematic projections only. `review_register.csv` records outstanding evidence and review actions.

## Technical context

FHWA, *Comprehensive Design Example for Prestressed Concrete Girder Superstructure with Commentary*, Design Step 5.7.4, historical end-zone example.

https://www.fhwa.dot.gov/Bridge/lrfd/fhwanhi04043.pdf

FHWA, *Structural Design with UHPC Workshop Manual*, Figure 34 and Table 13, discussion of splitting and bursting mechanisms and comparison of provisions. The Maraval trial does not assume UHPC.

https://www.fhwa.dot.gov/resourcecenter/teams/structures-geotechnical-hydraulics/Structural_Design_UHPC_Workshop_Manual.pdf
