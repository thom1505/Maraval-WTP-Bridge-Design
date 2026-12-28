# R31 — Drawing overlay and preliminary design screening

The user identifies Layout2 as the drawing produced and verified by the surveying team. The surveying team reports mean sea level (MSL) as the elevation reference. The verification scope, control coordinates, specific vertical datum and benchmark are not documented in the supplied PDF.

The drawing overlay reproduces a crop of the supplied Layout2 plan and adds the approximate R30 reference axes. The full original Layout2 PDF and a rendered sheet are included as Layout2_Survey_Drawing.pdf and survey_layout2_full.png. The location map is from the second supplied PDF. Neither is a new survey. R30's plotted points are projections of printed label centres, not measured ground points. The precise vertical datum and benchmark, bed levels, bearing positions and hydraulic design levels remain unconfirmed.

## Design screening

The code reuses the archived R09 moving-load and R10 staged elastic screening methods in `research/R22/revisions`. It compares hypothetical simply supported spans of 15, 20 and 25 m and live-load shares of 25%, 35% and 45%. The 15 m trial is numerically close to the approximate drawn edge length, which does not establish bearing-centre span. The previous 20 m and 25 m cases remain alternatives.

The trial section and loads are unchanged from R10. The R10 factors, prestress, material strengths, lane assumptions, effective width and load shares are assumptions. The legacy rectangular-block resistance estimate uses assumed strand stress and a trial resistance factor. It is not the R22 strain-compatible calculation and is not a code check. No reinforcement or bearing design has been established. The CSV includes stresses with compression positive and the legacy conditional resistance ratio for review.

## Reproduce

From `research/R31` run `python design_screen.py` and `python -m unittest test_design_screen.py`. The script requires the existing R22 archive. To recreate the figures, install pymupdf, pillow and matplotlib, then run `python build_figures.py --layout "path/to/Layout2.pdf" --context "path/to/context.pdf"` using the original supplied PDFs. Layout2_Survey_Drawing.pdf is included here. The separate location-context PDF is not included. R30's reference axes and label tables are also required.

## Design work remaining

Request the surveying team's control and datum information, point coordinates, road edges, river cross-sections and bed elevations. Confirm bearing locations and the available hydraulic opening against those records. Determine design flood, water levels, freeboard, scour and foundation conditions. Confirm governing criteria, vehicle access, actual deck geometry, material properties and load distribution. Complete independently checked structural, detailing, construction-stage, bearing and foundation design before any construction use.

**Preliminary research only. No construction or design approval is implied.**
