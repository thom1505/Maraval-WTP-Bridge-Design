# R50 — Trial deck service stress and shear demand

**Preliminary analytical screening only.** This work does not establish a reinforcement schedule, shear resistance, crashworthiness or construction approval.

## Model and loads

R50 imports the R49 transverse beam and R48 reaction model. The trial deck is 3.30 m wide, 200 mm thick, supported at transverse coordinates −1.20, 0 and +1.20 m. Supports are rigid and bilateral. The 750 mm flange width, 150 mm web width, 50 mm cover and 16 mm bars are trial dimensions. The model omits plate action, girder flexibility, wheel contact area, barrier weight, utilities and construction loads.

The moving 32 kip axle has two 16 kip point wheels spaced 6 ft apart. Trial wheel setback is 1 ft from the physical deck edge. The live effect uses 33% dynamic allowance and 1.2 multiple presence factor. Trial longitudinal distribution widths are 1.0, 1.5 and 2.0 m. These widths have not been established by a governing design method. The model excludes lane loading for this simplified transverse axle screen.

## Service stress

The service comparison uses slab and surfacing loads of 4.80 and 1.725 kPa without strength load factors. The moving axle effect retains the trial dynamic and presence factors. R49 evaluates 331 transverse cuts and searches wheel placement within each cut. The reported global moment extrema are sampled across the deck.

For each face, a singly reinforced, fully cracked elastic transformed section is evaluated at the absolute service moment. The trial elastic moduli are 200,000 MPa for steel and 30,000 MPa for concrete. The effective depth is 142 mm. The neutral axis satisfies b c²/2 = n As (d − c), where n = Es/Ec. Steel stress is n M (d − c)/Icr. The model ignores tensile concrete and opposite-face steel. A cracked-section stress is conditional on the section being cracked.

The historical FHWA example uses a crack-control stress expression Z/(dc Ac)^(1/3), limited here to 0.6 fy. The comparison adopts Z = 130 kip/in and Ac = 2 dc × spacing, with clear cover capped at 2 in for this reference calculation. This historical comparison does not establish compliance with current or local criteria. Actual exposure, cover, bar arrangement, minimum reinforcement and service combinations require confirmation.

## Shear demand

At each trial flange face and at one effective depth into the adjacent bay, the transverse free-body shear equals the sum of reactions to the left of the cut minus the loads to its left. The axle search splits the placement range at support and cut crossings and includes one-sided limits at shear jumps. Uniform dead load is integrated across the deck. Strength factors are 1.25 for slab, 1.50 for surfacing and 1.75 for live load. The outer overhang has no face-plus-depth cut where it falls outside the deck.

These are one-way shear demands per metre under the assumed strip widths. They do not establish the governing code critical section or resistance. Punching/local wheel shear, anchorage, development, barrier collision and overhang extreme-event checks remain open.

## Barrier inputs

See barrier_inputs.csv for the information needed to assess collision loading. Obtain the owner-approved barrier system and applicable design criteria before assigning collision forces or reinforcement. A qualified bridge engineer should review the complete deck and barrier design.

## Reproduce

From the repository root

    python research/R50/service_check.py
    python research/R50/shear_demand.py
    python research/R50/build_figure.py
    python -m unittest discover -s research/R50 -v

The CSV files contain the service summary, spacing sensitivity and signed shear envelopes. The SVG plots bottom-face stresses and the historical reference. Tests check transformed-section equilibrium, linearity, shear jumps, overhang integration and containment of dense wheel-placement samples.

## References

- FHWA, [LRFD steel girder design example](https://www.fhwa.dot.gov/bridge/Lrfd/fhwanhi04041_steel.pdf), historical crack-control formulation.
- FHWA, [Prestressed Concrete Girder Superstructure Bridge Design Example](https://www.fhwa.dot.gov/bridge/lrfd/pscus04.cfm), historical deck design and overhang discussion.
- [R49 assumptions and method](../R49/README.md) and [R48 model](../R48/transverse_screen.py).

Confirm the applicable jurisdiction, owner requirements and code edition with the responsible engineer.
