# R45 — Survey evidence and conditional scour screening

**Research screening only. Not a hydraulic model or construction design.**

## Drawing review

The supplied Layout2 sheet is a vector drawing of the access road and river. It states 1:500 and metres. Its elevation-datum field appears blank. Mean sea level was reported by the user, but a named datum, benchmark and survey tie have not been established. Its PDF measurement viewport uses /RL and does not contain /GCS, /GPTS or /LPTS. The separate location-context PDF contains /GEO viewport metadata. That does not establish the coordinate relationship or survey accuracy of Layout2.

R30's printed-label profiles are approximate proxies. They do not establish a river-bed cross section, water surface, soffit or hydraulic opening. The context map is useful for orientation. Neither sheet supplies a design flood, bed gradation or foundation parameters. The evidence register lists the information required to proceed. Source drawings are not redistributed here.

## Conditional calculation

The script implements FHWA HEC-18 (fifth edition) equations 4.2 and 6.4 in SI units. It assumes a noncohesive bed, a rectangular approach and opening, equal upstream and contracted D50, all flow through the opening and a long clear-water contraction. It compares approach velocity with the critical velocity for incipient motion as a preliminary regime screen. Where the approach velocity is below the threshold it evaluates the clear-water equation. Otherwise no scour value is reported. The positive difference from the assumed existing depth is reported, with negative differences clipped to zero.

The 81 cases use entirely hypothetical inputs. Discharge is 25, 50 or 100 m³/s, opening width 10, 12.5 or 15 m, existing opening depth 1, 2 or 3 m, and D50 0.5, 5 or 50 mm. Approach width and depth are fixed at 20 m and 2 m. These values are not measured site parameters or design recommendations. No return periods are assigned.

The regime screen is not a sediment study. The model omits live-bed scour, local abutment and pier scour, long-term bed change, pressure flow, overtopping, debris, backwater and lateral flow distribution. A zero positive estimate does not demonstrate absence of scour. The illustration must not be used to choose a foundation elevation or bridge span.

## Reproduce

    python research/R45/scour_screen.py
    python -m unittest discover -s research/R45 -v
    python research/R45/build_figure.py

The first two commands use the Python standard library. The figure requires matplotlib. See the CSV for every scenario and blank results for inapplicable regimes. The figure shows continuous illustrative variations at a fixed 12.5 m opening and 2 m depth. The 0.5 mm case has no clear-water candidate in the plotted range.

## References

- FHWA, *Evaluating Scour at Bridges*, fifth edition, equations 4.2 and 6.4–6.5. https://www.fhwa.dot.gov/engineering/hydraulics/pubs/hif12003.pdf
- USACE, *Computing Scour at Bridges*. https://www.hec.usace.army.mil/confluence/cwmsdocs/rasum/6.2/computing-scour-at-bridges-39299083.html

The governing local design criteria and applicability of these US references require confirmation by the responsible engineer.
