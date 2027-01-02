"""Build the PDF report from the comparison outputs. Requires matplotlib, reportlab."""
import csv, json, hashlib, sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.utils import ImageReader

data=Path(sys.argv[1])
out=Path(sys.argv[2]);out.parent.mkdir(parents=True,exist_ok=True)
m=json.loads((data/"metrics.json").read_text())
with (data/"section_comparison.csv").open() as f: rows=list(csv.DictReader(f))
with (data/"afflux_comparison.csv").open() as f: aff=list(csv.DictReader(f))
with (data/"sensitivity_metrics.csv").open() as f: sens=list(csv.DictReader(f))
plotdir=out.parent/".maraval_plots";plotdir.mkdir(exist_ok=True)
plt.rcParams.update({"font.size":9,"axes.spines.top":False,"axes.spines.right":False,
                     "axes.labelcolor":"#243c4b","text.color":"#243c4b",
                     "xtick.color":"#405663","ytick.color":"#405663"})
teal="#007c83";orange="#bd542d";navy="#263e50"
def make_plot(filename, series, ylabel):
    fig,ax=plt.subplots(figsize=(8,3.05))
    ax.axvspan(290,310,color="#dcebea",alpha=.85,label="20 m restriction")
    for x,y,label,color,style in series:
        ax.plot(x,y,style,color=color,lw=1.8,label=label)
    ax.set(xlim=(250,335),xlabel="Distance from upstream end (m)",ylabel=ylabel)
    ax.grid(axis="y",color="#dce4e6",lw=.6)
    ax.legend(loc="best",frameon=False,fontsize=8,ncol=2)
    fig.tight_layout(pad=1.1)
    fig.savefig(plotdir/filename,dpi=180,facecolor="white")
    plt.close(fig)
b=sorted((r for r in rows if r["case_id"]=="B02"),key=lambda r:float(r["distance_from_upstream_m"]))
x=[float(r["distance_from_upstream_m"]) for r in b]
make_plot("stage.png",[(x,[float(r["hecras_ws_m"]) for r in b],"HEC-RAS",teal,"-"),
                      (x,[float(r["python_ws_m"]) for r in b],"R58C Python",orange,"--")],"Water surface (m)")
a=sorted(aff,key=lambda r:float(r["distance_from_upstream_m"]))
x=[float(r["distance_from_upstream_m"]) for r in a]
make_plot("afflux.png",[(x,[float(r["hecras_afflux_m"]) for r in a],"HEC-RAS",teal,"-"),
                       (x,[float(r["python_afflux_m"]) for r in a],"R58C Python",orange,"--")],"Afflux (m)")

c=canvas.Canvas(str(out),pagesize=A4)
W,H=A4
ink=HexColor("#203a4a"); muted=HexColor("#506875"); accent=HexColor(teal)
light=HexColor("#edf4f4"); border=HexColor("#d4e1e4")
styles={
 "body":ParagraphStyle("body",fontName="Helvetica",fontSize=10,leading=15,textColor=ink),
 "small":ParagraphStyle("small",fontName="Helvetica",fontSize=8.5,leading=12.5,textColor=muted),
}
def para(text,x,y,w,style="body"):
    p=Paragraph(text,styles[style]);_,h=p.wrap(w,700);p.drawOn(c,x,y-h);return y-h
def label(text,x,y,size=12,color=ink,font="Helvetica-Bold"):
    c.setFillColor(color);c.setFont(font,size);c.drawString(x,y,text)
def header(page,subtitle):
    c.setFillColor(accent);c.rect(0,H-7,W,7,fill=1,stroke=0)
    label("MARAVAL  /  R58F",42,H-34,10,accent)
    label(subtitle,42,H-65,23)
    c.setStrokeColor(border);c.line(42,36,W-42,36)
    label("Synthetic hydraulic benchmark  |  HEC-RAS 7.0.2",42,22,8,muted,"Helvetica")
    label(f"{page} / 3",W-69,22,8,muted,"Helvetica")
def table(headers,rows,x,y,widths):
    height=25
    for i,row in enumerate([headers]+rows):
        c.setFillColor(ink if i==0 else light if i%2 else white)
        c.rect(x,y-height,sum(widths),height,fill=1,stroke=0)
        xx=x
        for j,(value,w) in enumerate(zip(row,widths)):
            c.setFillColor(white if i==0 else ink)
            c.setFont("Helvetica-Bold" if i==0 else "Helvetica",9)
            c.drawString(xx+8,y-16,str(value));xx+=w
        y-=height
    return y

header(1,"Model comparison")
y=H-91
y=para("Two saved subcritical plans were compared at all 121 matched sections per case. B01 is the uniform 30 m control. B02 has an idealised 20 m restriction from 290 to 310 m along the reach.",42,y,W-84)-18
label("Water-surface agreement",42,y,14);y-=12
y=table(["Case","RMSE (m)","Max |difference| (m)","Worst river station"],
        [["B01",f'{m["B01"]["metrics"]["ws_m"]["rmse"]:.6f}',f'{m["B01"]["metrics"]["ws_m"]["max_absolute"]:.6f}',"575 m"],
         ["B02",f'{m["B02"]["metrics"]["ws_m"]["rmse"]:.6f}',f'{m["B02"]["metrics"]["ws_m"]["max_absolute"]:.6f}',"295 m"]],42,y,[65,90,157,198-42])
y-=22
label("Afflux at river station 320 m",42,y,14);y-=14
af=m["afflux_at_rs320"]
y=table(["R58C Python","HEC-RAS","HEC - Python"],
        [[f'{af["python_afflux_m"]:.6f} m',f'{af["hecras_afflux_m"]:.6f} m',f'{af["difference_m"]:+.6f} m']],42,y,[160,160,148])
y-=15
y=para("Afflux is B02 water surface minus B01 water surface at the same station. At 320 m, HEC-RAS is 0.024305 m higher, about 4.9% of the Python afflux. The peak upstream of the restriction occurs at station 315 m in both profiles.",42,y,W-84)-20
label("Interpretation",42,y,14);y-=10
y=para("The control agrees within 0.5 mm at every section. The restricted case differs most at station 295 m, where HEC-RAS is 0.100857 m higher. Agreement in the control does not establish agreement through the contraction and expansion.",42,y,W-84)-15
y=para("Both plan files specify Subcritical Flow. Both HDF files report a finished steady simulation. The comparison checks the idealised station-elevation geometry, bank stations, Manning n and loss coefficients against the reference. Maximum geometry difference is under 0.000001 m, consistent with stored precision.",42,y,W-84,"small")
c.showPage()
header(2,"Profiles near the restriction")
y=H-92
y=para("The shaded interval marks the 20 m restriction. Distances are measured from the upstream end. The plots use the original 5 m section spacing.",42,y,W-84,"small")-14
label("B02 water surface",42,y,13);y-=5
c.drawImage(str(plotdir/"stage.png"),42,y-206,width=511,height=195,mask="auto");y-=226
label("Afflux relative to B01",42,y,13);y-=5
c.drawImage(str(plotdir/"afflux.png"),42,y-206,width=511,height=195,mask="auto");y-=226
y=para("Negative afflux at some sections within the restriction is possible because the comparison is of local water surface elevations. The upstream afflux at 320 m is evaluated outside the restriction.",42,y,W-84,"small")
c.showPage()
header(3,"Method and next checks")
y=H-91
label("Additional comparisons",42,y,14);y-=12
y=table(["Case","EG RMSE (m)","Velocity RMSE (m/s)","Froude RMSE"],
        [[case,f'{m[case]["metrics"]["eg_m"]["rmse"]:.6f}',
          f'{m[case]["metrics"]["velocity_ms"]["rmse"]:.6f}',
          f'{m[case]["metrics"]["froude"]["rmse"]:.6f}'] for case in ("B01","B02")],
        42,y,[60,115,150,143])
y-=10
y=para("HEC-RAS Froude values were derived from channel velocity and hydraulic depth using g = 9.81 m/s². Errors are HEC-RAS minus Python, evaluated over all 121 matched sections. No acceptance threshold was specified.",42,y,W-84,"small")-16
label("Exploratory sensitivity",42,y,14);y-=10
y=para("The R58C solver applies transition losses when width changes and averages the two friction slopes. An exploratory re-solve using velocity-head change to select the transition coefficient reduced B02 water-surface RMSE against HEC-RAS from 0.028644 m to 0.004144 m. Also using average conveyance reduced it to 0.002228 m.",42,y,W-84)-9
y=para("These tests suggest that loss formulation contributes to the discrepancy. They do not establish the exact cause. The saved HEC-RAS plans use a 0.003 m standard-step tolerance. Retain the original plans and test a tighter tolerance and matched friction options in separate plans.",42,y,W-84)-15
label("Scope and provenance",42,y,14);y-=10
y=para("This is a synthetic rectangular-channel comparison. It does not include a surveyed bridge structure, calibration observations, or field validation. Do not use these afflux values as a bridge design approval.",42,y,W-84)-8
y=para("Inputs: uploaded R58F results ZIP, B01 and B02 plan HDFs and plan files. Python reference: R58C python_reference_profiles.csv at commit cd3e947f3ba1f5478743e226ea3699e296c3071e. Analysis scripts and section-level results accompany this report.",42,y,W-84,"small")-8
y=para("Method references: USACE HEC-RAS Hydraulic Reference Manual, Friction Loss Evaluation; HEC-RAS User's Manual, Performing a Steady Flow Analysis. Sensitivity variants use ideal rectangular sections and do not reproduce all HEC-RAS settings.",42,y,W-84,"small")
c.showPage();c.save()
