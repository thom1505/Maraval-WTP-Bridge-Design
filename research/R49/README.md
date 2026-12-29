# R49 — Trial transverse deck bending and flexural steel sensitivity

**Preliminary calculations only. No reinforcement schedule or construction design is established.**

## Bending model

R49 uses the R48 uniform-EI transverse beam on three rigid vertical supports. The R32 trial deck is 3.30 m wide, with 1.20 m girder spacing and 0.45 m overhangs. The slab is assumed 0.20 m thick. Dead loads are 4.80 kPa slab weight and 1.725 kPa surfacing. Barriers, utilities, haunches and construction loads are excluded.

The transverse live-load example uses one 32 kip axle with two equal point wheel loads, 6 ft apart. The wheel centre is moved within the R48 trial placement domain, with a 1 ft setback from the physical deck edge. Actual parapet faces and usable roadway are unknown. The trial dynamic allowance is 33%, multiple presence factor 1.2 and Strength I factors are 1.25, 1.50 and 1.75 for slab, surfacing and live effects respectively. No lane load is included in this simplified transverse axle screen. Placement and load criteria require owner review.

The wheel effect is divided by trial longitudinal distribution widths of 1.0, 1.5 and 2.0 m. These are sensitivity inputs, not code-derived widths. The model evaluates wheel-placement extrema at each of 331 transverse cuts. The reported overall extrema are sampled. It omits girder flexibility, deck cracking, wheel contact patches and longitudinal plate action.

The reference-section table includes illustrative offsets of one-third of the 0.75 m flange width for interior negative moments, capped at 15 in, following the historical FHWA example. Exterior web faces are also shown. Actual design sections and overhang treatment require confirmation.

## Flexural steel sensitivity

The steel calculation uses a singly reinforced rectangular compression block, trial 35 MPa concrete, 420 MPa steel, 200 GPa steel modulus, 0.90 resistance factor and 0.80 block-depth factor. The assumed 50 mm cover and 16 mm bar diameter give an effective depth of 142 mm. These inputs are illustrative, including the equal cover assumed on both faces. The calculation checks the assumed tension-steel yield condition.

The reported area is the flexure-only mathematical demand for the sampled moment. It excludes minimum reinforcement, service cracking, shear, anchorage, development, spacing, durability and detailing. It also excludes barrier collision and overhang extreme-event checks. The values cannot be used as a bar schedule.

## Reproduce

    python research/R49/deck_bending.py
    python research/R49/steel_sensitivity.py
    python research/R49/build_figure.py
    python -m unittest discover -s research/R49 -v

The bending code reads the R48 transverse model. Outputs include the full sampled envelope, reference sections, steel sensitivity and SVG figure.

## References

- FHWA, [Prestressed Concrete Girder Superstructure Bridge Design Example, deck design steps](https://www.fhwa.dot.gov/bridge/lrfd/pscus04.cfm). This historical example describes transverse axle placement and equivalent strip widths.
- FHWA, [LRFD for Highway Bridge Superstructures Reference Manual](https://www.fhwa.dot.gov/bridge/pubs/nhi15047.pdf).

Confirm the governing local criteria and code edition with the asset owner. Have the responsible bridge engineer verify actual deck geometry, loading, resistance, serviceability, overhang collision and detailing.
