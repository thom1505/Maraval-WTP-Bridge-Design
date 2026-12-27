# Maraval WTP bridge — R06 preliminary screening

**Not for construction.** This is a desktop sensitivity check. No bridge
hydraulic model, surveyed design elevation, scour calculation or structural
capacity check has been completed in R06.

## Basis and evidence

- R04 and R05 from the Maraval-WTP-Bridge-Design repository provide the
  preliminary geometry and exploratory hydrograph peaks.
- The supplied Layout2 PDF shows the access road and river crossing and is
  labelled 1:500, distances in metres. Its elevation datum and grid reference
  are not populated in the visible title block. The PDF alone does not establish
  surveyed channel geometry, bed levels or a bridge soffit elevation.
- R04 reports a DEM outlet elevation of 52.24 m and apparent drawing levels
  near the crossing of roughly 17–19 m. Confirm point locations, vertical
  datums, units and transformations before comparing or combining them.
  The difference could also reflect different locations or feature types.
- R04's 20 m opening, 7.5 m deck and 1 m freeboard are trial assumptions.
  Clear hydraulic width, support span and deck width are different quantities.

## Method

Run `python screening.py` with Python 3. The script reads the copied public
R05 summary and writes 144 combinations of 36 peak flows and four assumed
rectangular channel widths to `screening_results.csv`. It solves Manning's
uniform-flow equation using n = 0.035 and energy slope = 0.005, both assumed
in R04. It also calculates mean velocity, Froude number and rectangular
critical depth. Numerical flow residuals are checked.

For the R05 reference 150 mm, 120-minute hypothetical storm, the peak is
230.09 m³/s. The 20 m rectangular width gives normal depth 3.170 m and mean
velocity 3.629 m/s. These are idealised channel quantities, not predicted
water levels at the bridge. No return period is assigned to this storm.

The screen omits bridge contraction and expansion, skew, debris blockage,
tailwater, nonuniform flow, floodplain storage and road overtopping.
It cannot verify freeboard, scour resistance or structural adequacy.
R05 hydrographs are uncalibrated and assume uniform hypothetical storms.

## Next engineering work

1. Obtain the original CAD/survey data, horizontal and vertical reference
   systems, benchmark, surveyed river cross sections upstream and downstream,
   bank and road levels, utilities and proposed soffit/support locations.
2. Verify the catchment outlet and reconcile survey and DEM reference levels.
   Confirm local rainfall IDF data, design/check flood criteria and climate
   allowances with the client and relevant authorities.
3. Build and validate a hydrological model using observed rainfall and
   available flood marks or flow records. Develop hydrographs for agreed
   design and check events.
4. Model the reach and bridge alternatives in HEC-RAS, including surveyed
   sections, bridge geometry, tailwater, losses, overtopping and blockage
   sensitivity as appropriate. Compare upstream water levels against surveyed
   soffit and road elevations.
5. Complete channel stability and scour assessment with bed material and
   geotechnical data. Coordinate foundation and structural design with a
   qualified engineer using the governing local bridge standards and loads.

## Reference guidance

- USACE HEC-RAS bridge modelling documentation:
  https://www.hec.usace.army.mil/confluence/rasdocs/rasum/6.5/entering-and-editing-geometric-data/bridges-and-culverts
- FHWA HEC-20 stream stability guidance:
  https://www.fhwa.dot.gov/engineering/hydraulics/pubs/hif12004.pdf

These references inform the proposed workflow. Their applicability as
governing standards in Trinidad and Tobago has not been established.
