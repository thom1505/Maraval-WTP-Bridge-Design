"""Extend the R62 Word draft with R63 native-profile diagnostics."""
import argparse
from pathlib import Path
from copy import deepcopy
from docx import Document
from docx.shared import Inches


def build(source, figure, output):
    doc = Document(source)
    paragraphs = doc.paragraphs
    discussion = next(p for p in paragraphs if p.text.strip() == "IV. Discussion")
    def before(text="", style="Normal"):
        return discussion.insert_paragraph_before(text, style=style)
    before("F. Local energy closure in the native profiles", "Heading 2")
    before("For each pair of adjacent sections, we subtracted estimated friction "
           "and transition losses from the native energy drop. River-station "
           "differences served as reach-length proxies. The transition coefficient "
           "was 0.3 for increasing velocity head and 0.5 for decreasing velocity head. "
           "We compared arithmetic, geometric, harmonic and average-conveyance "
           "friction rules and accumulated the signed residual downstream [11].")
    before("Across 120 edges in B02, mean absolute residuals were 0.247, 0.158, "
           "0.146 and 0.122 mm, respectively. Average conveyance gave a 50.6% "
           "lower mean absolute residual than arithmetic averaging. The largest "
           "absolute residuals were 1.547 mm for average conveyance and 8.225 mm "
           "for arithmetic averaging. For B01, all four mean absolute residuals "
           "were approximately 0.0112 mm.")
    p = before()
    p.alignment = 1
    p.add_run().add_picture(str(figure), width=Inches(3.35))
    for prop in p._p.xpath(".//wp:docPr"):
        prop.set("descr", "B02 local and cumulative energy residuals for four friction rules.")
    before("Fig. 8. B02 energy residuals by river station. (a) Local residuals "
           "and (b) cumulative signed residuals. Shading marks stations 290–310 m. "
           "Station differences approximate reach lengths.")
    conclusion = next(p for p in paragraphs if p.text.strip() == "V. Conclusion")
    conclusion.insert_paragraph_before(
        "Residuals diverged most visibly near the restricted reach in B02. "
        "Signed cumulative closure can conceal cancellation between edges. "
        "The lowest residual under these assumptions does not identify the "
        "HEC-RAS internal formulation. Section conventions, reach lengths and "
        "output precision limit the reconstruction.")
    # Keep the existing IEEE-style bibliography and append the R63 package.
    last = next(p for p in reversed(doc.paragraphs) if p.text.startswith("[10]"))
    from docx.oxml import OxmlElement
    from docx.text.paragraph import Paragraph
    node = OxmlElement("w:p")
    last._p.addnext(node)
    newref = Paragraph(node, last._parent)
    if last._p.pPr is not None:
        node.insert(0, deepcopy(last._p.pPr))
    run = newref.add_run(
        "[11] Maraval WTP Bridge Design project, R63 native profile graph audit, "
        "source code and edge diagnostics. ")
    if last.runs and last.runs[0]._r.rPr is not None:
        run._r.insert(0, deepcopy(last.runs[0]._r.rPr))
    from docx.oxml.ns import qn
    from docx.opc.constants import RELATIONSHIP_TYPE as RT
    rid = doc.part.relate_to(
        "https://github.com/thom1505/Maraval-WTP-Bridge-Design/tree/main/research/R63-native-audit",
        RT.HYPERLINK, is_external=True)
    link = OxmlElement("w:hyperlink")
    link.set(qn("r:id"), rid)
    lr = OxmlElement("w:r")
    lt = OxmlElement("w:t")
    lt.text = "Online"
    lr.append(lt)
    link.append(lr)
    node.append(link)
    doc.save(output)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", type=Path, required=True)
    p.add_argument("--figure", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    build(a.source, a.figure, a.output)
