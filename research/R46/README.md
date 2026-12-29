# R46 — Survey-input hydraulic profile prototype

**Research prototype. No Maraval flood profile or bridge approval is established.**

## What it does

The Python program calculates a steady, subcritical, one-dimensional water surface between supplied cross sections using a restricted standard-step energy balance. It computes wetted area and perimeter by clipping each straight section segment at the water surface. Manning friction is evaluated at each section and averaged arithmetically over the reach. The velocity head coefficient is fixed at 1. A bracketed numerical search checks candidate subcritical roots within the surveyed banks.

The geometry must be a single valley with monotonically descending and ascending banks. One Manning n is used per section. Chainage increases downstream and differences represent reach lengths. The downstream water level and discharge must be supplied in a common documented vertical datum. A source description is required, but the program cannot verify it.

The implementation omits bridge structures, contraction and expansion losses, floodplain subdivisions, lateral inflows, unsteady flow, mixed regimes and sediment transport. It is unsuitable for bridge backwater, overtopping or flood mapping. Root search samples the stage range and may miss roots in irregular geometry. Results require independent review and comparison with an established hydraulic model.

## Survey inputs

Copy the files in `templates/` and populate them with verified data. Keep the survey point records and provenance under the project team's data controls.

| Field | Meaning |
| --- | --- |
| section_id | Unique cross-section identifier |
| chainage_m | Distance along the reach, increasing downstream |
| station_m | Horizontal distance across the section, ordered from one bank to the other |
| elevation_m | Surveyed ground or bed elevation in the named vertical datum |
| manning_n | Reviewed roughness value for that section |
| discharge_m3s | Steady flow for the specified event |
| downstream_stage_m | Boundary water surface in the same datum |
| vertical_datum | Named datum and benchmark reference |
| source | Survey, hydrology and boundary-condition references |

The section CSV repeats chainage and n for each point. Include both bank ends above the water levels to be evaluated. Real compound sections with multiple channels or benches may require a more capable model. Obtain the survey date, point codes, accuracy, coordinate reference system, benchmark tie, bed cross sections upstream and downstream, bridge soffit and abutment geometry, design and check flows, and downstream boundary information. Do not convert the R30 label profiles into bed sections.

## Run the synthetic example

    python research/R46/profile_solver.py --sections research/R46/synthetic/sections.csv --scenario research/R46/synthetic/scenario.json --out synthetic_result.csv
    python -m unittest discover -s research/R46 -v
    python research/R46/plot_profile.py synthetic_result.csv synthetic_result.svg --title "Synthetic test only"

The included example is a constructed rectangular channel with uniform flow. Its stage and discharge are synthetic. The tests check analytic geometry, a uniform-flow solution, a backwater calculation and invalid input handling. They do not establish agreement with HEC-RAS or field measurements.

## Reference

USACE HEC-RAS Hydraulic Reference Manual, Equations for Basic Profile Calculations. https://www.hec.usace.army.mil/confluence/rasdocs/ras1dtechref/7.0/theoretical-basis-for-one-dimensional-and-two-dimensional-hydrodynamic-calculations/1d-steady-flow-water-surface-profiles/equations-for-basic-profile-calculations

The prototype is a simplified implementation of the energy-balance approach. It is not HEC-RAS.
