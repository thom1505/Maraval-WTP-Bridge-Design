"""Build the revised editable IEEE-style draft from the supplied manuscript."""
from pathlib import Path
from docx import Document
from docx.shared import Inches,Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
R=Path(__file__).resolve().parent
d=Document(R/'input/ieee_template.docx')
p=d.paragraphs
# Keep the original styles, headings, equations, references and figures.
p[4].runs[-1].text=('Hydraulic opening thresholds can be estimated from lossless energy balances, but predictions may change with roughness, slope and opening shape. We compared tree regressors and physics-based interpolation using 12 held-out synthetic flow groups. On 35 commonly resolved nominal trials, combined interpolation had a mean absolute threshold error of 0.00635 m, compared with 0.167 m for extra trees and 0.390 m for random forest. An audit of the parameter-shift experiment found that rounding the analytical solution to the search grid produced errors of 0.0238–0.0246 m. A new trapezoidal-opening experiment showed increasing errors for the tested tree models as side slopes moved beyond the training range. These experiments use idealised channels. Two schematic HEC-RAS profiles provide a separate loss-rule sensitivity check. Independent field validation remains outstanding.')
p[9].runs[0].text=('We compare nominal and shifted-parameter predictions against an analytical reference, examine transfer to trapezoidal openings, and assess loss-rule sensitivity in two schematic Python and HEC-RAS profiles. The experiments separate search resolution from prediction error. The work does not establish the adequacy of the proposed bridge.')
p[54].runs[0].text=('The parameter-transfer tests share a deterministic generating equation. Group holdout prevents direct reuse of the same flow group, but it does not establish performance on observed events. The additional geometry test covers one family of idealised trapezoids. The parameter ranges and grid spacing are exploratory. Unresolved trials and near-threshold sign errors matter alongside MAE.')
p[65].runs[0].text=('Combined interpolation recovered the idealised rectangular threshold more accurately than the tested tree models on the common nominal trials. Under parameter shift, adaptive interpolation used the governing equation at the requested parameters, and much of its error reflected grid spacing. In the trapezoidal test, providing side slope improved average errors in several comparisons, while extrapolation errors remained substantial. The HEC-RAS comparison showed sensitivity to loss rules without establishing the source of the original discrepancy. Independent field evidence is needed before these results can inform a site-specific design decision.')
def insert_before(anchor,text,style=None):
 q=d.add_paragraph(text,style=style)
 anchor._p.addprevious(q._p)
 return q
# Original section references remain stable after insertion.
anchor=p[33]
insert_before(anchor,'E. Geometry transfer experiment','Heading 2')
insert_before(anchor,'We retained the nominal rectangular approach and replaced the opening with a symmetric trapezoid of bottom width b and side slope z (horizontal distance per unit vertical rise). At depth y, A = by + zy² and top width T = b + 2zy. With equal approach and opening invert elevations, unit energy coefficient and no losses, critical depth satisfies Q²T/(gA³) = 1. The minimum specific energy is y + Q²/(2gA²). We solved for critical depth and then for the bottom width at which this energy equals the approach energy. A zero-width limit was allowed in the solver; all tested thresholds were inside the search bracket.')
insert_before(anchor,'The training slopes were z = 0, 0.5 and 1. Test slopes were 0.75, 2 and 3. Each of 12 flow groups was withheld in turn. Trees used Q, B and b, with or without z, and 100 estimators at seeds 42, 43 and 44. Training included B = 30, 40 and 50 m and b = 15, 20, 25 and 30 m. Thresholds were searched at B = 30 m on the 5–60 m grid with 0.05 m spacing. We compared these estimates with the continuous geometry-aware solution, its upward-rounded grid value, and the rectangular assumption. The analytical solution defines the synthetic target.')
# Place the satellite results and geometry results before the discussion.
anchor=p[52]
p[56].runs[0].text='D. Satellite context and field evidence'
for i in range(56,64):
 anchor._p.addprevious(p[i]._p)
insert_before(anchor,'E. Grid resolution and geometry transfer','Heading 2')
insert_before(anchor,'For the R61 parameter-shift trials, the exact rectangular threshold rounded upward to the 0.05 m grid had MAEs of 0.02380 m (interior, 180 trials) and 0.02457 m (exterior, 144 trials). Adaptive interpolation had MAEs of 0.02547 m and 0.02587 m. The rounded exact result matched the adaptive estimate in 274 of 324 trials. The grid therefore accounts for much of the apparent adaptive error. This audit does not remove the difference in information supplied to the methods.')
insert_before(anchor,'In the trapezoidal test, the rectangular assumption overestimated bottom width by 1.58, 4.28 and 6.50 m on average at z = 0.75, 2 and 3, respectively. With z supplied, mean ET errors across the three seeds were 0.272, 2.327 and 4.549 m. Corresponding RF errors were 1.943, 2.750 and 4.969 m. Each model resolved all 36 trials at each test slope. The exact solution on the grid had MAEs of 0.0251, 0.0228 and 0.0242 m. The results apply to this synthetic design and these three seeds.')
q=insert_before(anchor,'')
q.alignment=WD_ALIGN_PARAGRAPH.CENTER
q.paragraph_format.keep_with_next=True
q.add_run().add_picture(str(R/'figures/Fig07_geometry.png'),width=Inches(3.28))
caption=insert_before(anchor,'Fig. 7. Threshold MAE by held-out side slope. Tree lines show means across three seeds and bars show the seed range. The rectangular assumption uses the continuous rectangular formula.')
caption.paragraph_format.keep_together=True
insert_before(anchor,'The trapezoidal threshold was computed from the same lossless energy model used to generate the labels. It supplies a reference for this experiment. The comparison cannot establish accuracy for a real bridge with contraction losses, debris or surveyed irregular sections. The rectangular assumption estimates a different geometry and should not be interpreted as a design clearance.')
# The project package is supplied alongside this draft.
insert_before(p[66],'Code and data for the grid audit and geometry experiment are supplied in the R62 supplementary package. The package includes the synthetic inputs, predictions, summaries and instructions. The supplement is available in the project repository under research/R62.')
# Apply consistent journal typography while retaining equation formatting.
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
normal=d.styles['Normal']
normal.font.name='Times New Roman'
normal.font.size=Pt(10)
normal.paragraph_format.line_spacing=1.0
normal.paragraph_format.space_after=Pt(3)
for stname in ('Title','Heading 1','Heading 2'):
 st=d.styles[stname]
 st.font.name='Times New Roman'
 st.paragraph_format.keep_with_next=True
for q in d.paragraphs:
 for run in q.runs:
  run.font.name='Times New Roman'
 if q.style.name=='Title':
  q.alignment=WD_ALIGN_PARAGRAPH.CENTER
  for run in q.runs: run.font.size=Pt(18)
 elif q.style.name=='Heading 1':
  q.alignment=WD_ALIGN_PARAGRAPH.CENTER
  q.paragraph_format.space_before=Pt(8)
  q.paragraph_format.space_after=Pt(3)
  for run in q.runs:
   run.font.size=Pt(10)
   run.font.small_caps=True
 elif q.style.name=='Heading 2':
  q.paragraph_format.space_before=Pt(6)
  q.paragraph_format.space_after=Pt(3)
  for run in q.runs:
   run.font.size=Pt(10)
   run.bold=True
   run.italic=True
 elif q.text.startswith('Fig. '):
  q.paragraph_format.keep_together=True
  q.paragraph_format.space_after=Pt(5)
  for run in q.runs:
   run.font.size=Pt(8.5)
   run.bold=False
   run.italic=False
 elif q.text.startswith('['):
  for run in q.runs: run.font.size=Pt(8.5)
for table in d.tables:
 for row in table.rows:
  for cell in row.cells:
   for q in cell.paragraphs:
    for run in q.runs:
     run.font.name='Times New Roman'
     run.font.size=Pt(8.5)
d.core_properties.author=''
d.core_properties.last_modified_by=''
d.core_properties.comments=''
d.core_properties.title='Hydraulic Threshold Prediction Under Parameter Shift: A Comparative Study of Machine Learning and Physics-Based Methods'
out=R/'Maraval-Hydraulic-Threshold-Extended-IEEE.docx'
d.save(out)
print(out)
