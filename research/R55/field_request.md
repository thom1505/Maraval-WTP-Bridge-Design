# Maraval Water Works | Survey records request

**Purpose** — Recover the survey control for the access bridge and establish which recorded points describe the road, structure, banks and channel. Please cross-check the [Layout2 plan](../R31/Layout2_Survey_Drawing.pdf) against **Field Book 148**. The title block shows a 1:500 horizontal scale, a Cassini grid reference and a date printed as 22 03 05. The sheet leaves the elevation datum and reference station fields blank.

## Records to locate first

- The field book pages or survey job reference for the crossing, original point register and the native drawing with its complete coordinate system and units. Include any later surveys and changes to the road or bridge.
- The named vertical datum and its realisation, benchmark ID and description, published level and date, levelling run to the site, closure and independent checks. Please confirm what the reported mean sea level reference denotes and document any local or assumed level origin.
- Identifiable control points common to the drawing and current survey, with coordinates, point descriptions, precision and check points withheld from the fit. The existing [R36 affine check](../R36/register_profile.py) needs three or more distributed non-collinear fit points and independent checks. Select the transformation to suit the actual control.
- Original point codes, coordinates and elevations for the 25 [printed readings](label_vectors.svg). Explain units, feature, point location, observation date and any leader displacement. Label IDs below refer to graphics in the PDF. Use the field book's own point IDs to identify the observations.

| Priority | Reading to trace | Question for the records review |
|---|---|---|
| Bridge overlap | 06 at 17.608 m and 11 at 16.071 m | Which two features and ground positions do the overlapping figures describe? |
| Gate | 17 at 19.95 m and 18 at 19.978 m | Are these readings on the entrance, road edge or another feature? |
| River corridor | 13 at 15.358 m | Is this point on a bank, in the channel or elsewhere? It produces the largest apparent mismatch. |
| Near the crossing | 04, 05, 07, 10 and 12 | Which features were observed and do any have a common benchmark and a repeat survey? |

## If a new survey is required

Establish control first. Survey the existing low chord, abutment faces, piers if present, road crest and both approach edges. Survey the longitudinal bed line and sections across the bed, banks and active floodplain. Include changes in grade and lateral breaks. Record observation date, flow direction, water levels, controls and high-water marks with time and quality information.

Select sections using the actual flow paths and transitions. Under the [USACE HEC-RAS bridge guidance](https://www.hec.usace.army.mil/confluence/rasdocs/ras1dtechref/6.6/modeling-bridges/general-bridge-modeling-guidelines/cross-section-locations-for-bridges), cover the expanded downstream reach, the section near the downstream face, the section near the upstream face and the fully effective upstream approach. Include additional reach sections to assess boundary effects. The five R54 valley transects intersect on bends and cannot stand in for those locations.

## Return and review

Keep original control and private field records in the project survey workspace. Return the original observations with a signed control note and transformation details for review. Use the [field plan](../R53/design/field_plan.csv), [section points](../R53/design/section_points.csv) and [bridge points](../R53/design/bridge_points.csv) after confirming the datum, geometry and feature identities. Check current site conditions, hydrology, boundary conditions and calibration evidence before using the results for a bridge assessment.
