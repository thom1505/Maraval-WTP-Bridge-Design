"""Build an editable review manuscript from Manuscript.md and the figure PNGs."""
from pathlib import Path
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH
root=Path(__file__).resolve().parent
d=Document();sec=d.sections[0]
sec.top_margin=sec.bottom_margin=sec.left_margin=sec.right_margin=Inches(1)
normal=d.styles['Normal'];normal.font.name='Times New Roman';normal.font.size=Pt(11)
normal.paragraph_format.space_after=Pt(6)
normal.paragraph_format.line_spacing=1.15
foot=sec.footer.paragraphs[0];foot.alignment=WD_ALIGN_PARAGRAPH.CENTER
fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');foot._p.append(fld)
files=['Fig01_nominal_threshold','Fig02_native_reconciliation','Fig03_parameter_transfer',
       'Fig04_energy_residual','Map01_corridor','Map02_crossing_grid']
i=0
for line in (root/'Manuscript.md').read_text(encoding='utf-8').splitlines():
 line=line.strip()
 if not line:continue
 if line.startswith('# '):d.add_heading(line[2:],0)
 elif line.startswith('## '):d.add_heading(line[3:],1)
 elif line.startswith(('Figure ','Map ')) and i<len(files):
  p=d.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER
  p.add_run().add_picture(str(root/'figures'/(files[i]+'.png')),width=Inches(6.1))
  p.paragraph_format.keep_with_next=True
  p=d.add_paragraph(line)
  for r in p.runs:r.italic=True;r.font.size=Pt(9)
  i+=1
 else:d.add_paragraph(line)
assert i==len(files)
d.save(root/'Maraval-R61-Journal-Manuscript.docx')
