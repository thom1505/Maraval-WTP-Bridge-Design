# R35 — Conditional alignment envelope

## Evidence status

The survey team reportedly uses mean sea level (MSL). The specific vertical datum and benchmark are still undocumented in the material reviewed. Layout2's printed labels 17.532 m and 17.663 m are used only as hypothetical tie elevations. They are not verified road tie points. No design flood water elevation, governing freeboard, road grade limit or available approach length has been established.

## Calculation

Assume a level structural slab top with no wearing-course offset, straight approaches, constant structural depth d, water elevation W and required freeboard F. The clearance condition is top ≥ W + F + d. For a tie elevation z, horizontal run L and absolute grade limit g expressed as a fraction, top must lie between z − gL and z + gL. Intersect the two tie intervals with the clearance condition. An empty intersection indicates incompatibility under the imposed assumptions. The interval is a screening result, not a geometric or hydraulic design.

At W = 18.0 m, F = 1.0 m and d = 1.4 m, the minimum clearance-controlled top is 20.4 m. With 20 m runs and an assumed 8% grade bound, the highest common top is 19.132 m, leaving a 1.268 m gap. At top 20.4 m, the minimum straight runs at 8% are 35.850 m left and 34.213 m right. These are hypothetical lengths, not surveyed available land or approved grade criteria. Actual vertical curves, sight distance, drainage, pavement build-up and tie geometry may require longer runs or a different arrangement.

## Reproduce and use

Run `python alignment_envelope.py` to generate 36 synthetic cases using the R30 label table. Run `python -m unittest test_alignment_envelope.py` for the calculation and input checks. Install matplotlib and run `python build_figures.py` to recreate the plots and PDF.

Copy `inputs.template.json` to a private working file and enter reviewed values and source references. Use `python alignment_envelope.py --inputs your-inputs.json`. Survey and hydraulic datum identifiers must match. The reviewed flags are declarations supplied by the operator; the code cannot verify the sources, benchmark or engineering approval. Tie levels and horizontal runs refer to each side from the deck end to the proposed tie. The same absolute grade bound applies to both sides. The output is a screen only.

## Required evidence

See [survey and hydraulic request](survey_hydraulic_request.csv). Obtain survey control and road ties, river sections, the selected design event and hydraulic water levels on the same datum, and approved clearance and road criteria. The responsible designers should coordinate the bridge geometry and independently check the resulting design.

USACE's [HEC-RAS steady flow documentation](https://www.hec.usace.army.mil/confluence/rasdocs/ras1dtechref/6.3/basic-data-requirements/steady-flow-data) describes discharge, flow regime and boundary conditions needed for a steady water-surface calculation. Its use here does not imply a HEC-RAS model has been run for this site.

**Preliminary research only. Not for construction or design approval.**
