"""Build R32 concept figures and review PDF. Requires pymupdf, pillow, matplotlib."""
import csv
import json
from pathlib import Path
import fitz
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle, Polygon
import numpy as np

HERE=Path(__file__).resolve().parent
R30=HERE.parent/'R30'
SOURCE=HERE.parent/'R31'/'Layout2_Survey_Drawing.pdf'
NAVY='#17304b'; TEAL='#007e83'; RUST='#b75e28'; RED='#a64436'; PALE='#e2edf1'
K=500*.0254/72
WIDTH=3.3
SPAN=15.
# Reference location and direction from digitised plan edges, in displayed PDF points.
CENTER=np.array([380.6,368.4])
U=np.array([84.7,-9.55]); U=U/np.linalg.norm(U)
V=np.array([-U[1],U[0]])

def heading(fig,title,sub):
    fig.text(.07,.95,'MARAVAL WTP  /  R32',fontsize=11,color=TEAL,weight='bold')
    fig.text(.07,.90,title,fontsize=20,color=NAVY,weight='bold')
    fig.text(.07,.865,sub,fontsize=10,color=NAVY)
    fig.text(.07,.035,'CONCEPT ONLY  •  Assumed dimensions and levels. Not for construction.',
             fontsize=9,color=RED)

def base_crop(ax, bounds):
    with fitz.open(SOURCE) as doc:
        p=doc[0]; pix=p.get_pixmap(matrix=fitz.Matrix(3,3),alpha=False)
        im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
    x0,y0,x1,y1=bounds
    im=im.crop((3*x0,3*y0,3*x1,3*y1))
    ax.imshow(im,extent=(x0,x1,y1,y0))
    ax.set(xlim=(x0,x1),ylim=(y1,y0))
    ax.set_axis_off()

def plan():
    fig=plt.figure(figsize=(11,8.5)); heading(fig,'General arrangement — plan',
        'Original Layout2 background. Coloured geometry is an illustrative proposal.')
    ax=fig.add_axes([.07,.20,.86,.62])
    base_crop(ax,(290,315,475,410))
    a=CENTER-U*SPAN/(2*K); b=CENTER+U*SPAN/(2*K)
    corners=[a-V*WIDTH/(2*K),b-V*WIDTH/(2*K),b+V*WIDTH/(2*K),a+V*WIDTH/(2*K)]
    ax.add_patch(Polygon(corners,facecolor=TEAL,edgecolor=TEAL,alpha=.20))
    for offset in (-1.2,0,1.2):
        p=a+V*offset/K; q=b+V*offset/K
        ax.plot([p[0],q[0]],[p[1],q[1]],color=TEAL,ls='--',lw=1.5)
    for p in (a,b):
        q=p-V*(WIDTH/2+.55)/K; r=p+V*(WIDTH/2+.55)/K
        ax.plot([q[0],r[0]],[q[1],r[1]],color=RED,lw=3)
    da=a-V*3.3/K; db=b-V*3.3/K
    ax.annotate('',xy=da,xytext=db,arrowprops=dict(arrowstyle='<->',color=NAVY,lw=1.4))
    ax.text(*((da+db)/2-V*.65/K),'15.0 m trial bearing spacing',ha='center',
            va='center',fontsize=10,color=NAVY,bbox=dict(facecolor='white',alpha=.9,edgecolor='none'))
    fig.text(.07,.14,'Teal  /  trial deck and three girder axes',color=TEAL,fontsize=11)
    fig.text(.52,.14,'Red  /  assumed bearing lines',color=RED,fontsize=11)
    fig.text(.07,.095,'Trial width 3.3 m. Bearing locations, skew and deck edges require survey and design confirmation.',
             color=NAVY,fontsize=9)
    return fig

def elevation():
    fig=plt.figure(figsize=(11,8.5)); heading(fig,'Longitudinal profile and trial elevation',
        'Printed road levels and the hypothetical bridge elevation use separate vertical references.')
    ax=fig.add_axes([.12,.53,.78,.28])
    with (R30/'road_label_profile.csv').open() as f: rows=list(csv.DictReader(f))
    ax.scatter([float(r['station_m']) for r in rows],[float(r['printed_level_m']) for r in rows],
               color=TEAL,s=25)
    ax.set(xlabel='Approximate R30 road-axis distance (m)',ylabel='Printed level (m)')
    ax.set_title('Survey drawing labels projected to approximate axis',loc='left',color=NAVY,fontsize=11)
    ax.grid(alpha=.2)
    bx=fig.add_axes([.12,.15,.78,.27])
    bx.add_patch(Rectangle((0,-.2),15,.2,facecolor=PALE,edgecolor=NAVY))
    bx.add_patch(Rectangle((0,-1.4),15,1.2,facecolor='#c2d9df',edgecolor=NAVY))
    for x in (0,15):
        bx.add_patch(Polygon([(x,-1.4),(x-.35,-1.8),(x+.35,-1.8)],facecolor=RED,edgecolor=RED))
    bx.annotate('',xy=(0,-2.1),xytext=(15,-2.1),arrowprops=dict(arrowstyle='<->',color=NAVY))
    bx.text(7.5,-2.23,'15.0 m trial bearing spacing',ha='center',va='top',color=NAVY)
    bx.text(7.5,-.7,'1.2 m trial girder + 0.2 m slab',ha='center',va='center',color=NAVY)
    bx.set(xlim=(-1,16),ylim=(-2.7,.4),yticks=[0,-.2,-1.4],
           ylabel='Relative level (m)')
    bx.set_title('Schematic elevation — trial deck top = 0, arbitrary reference',loc='left',color=NAVY,fontsize=11)
    bx.spines[['top','right','bottom']].set_visible(False)
    bx.set_xticks([])
    fig.text(.12,.075,'Deck grade, flood level, bed level and foundations are not established.',color=NAVY,fontsize=9)
    return fig

def section():
    fig=plt.figure(figsize=(11,8.5)); heading(fig,'Trial transverse section',
        'Three prestressed I-girders are an illustrative arrangement. Reinforcement is unspecified.')
    ax=fig.add_axes([.08,.18,.84,.60])
    ax.add_patch(Rectangle((-1.65,-.2),3.3,.2,facecolor=PALE,edgecolor=NAVY,lw=1.6))
    # Vertical coordinate here is depth below the slab top.
    for x in (-1.2,0,1.2):
        for dx,y,w,h in [(-.375,0,.75,.2),(-.075,.2,.15,.75),(-.375,.95,.75,.25)]:
            ax.add_patch(Rectangle((x+dx,y),w,h,facecolor='#c2d9df',edgecolor=NAVY,lw=1.2))
        ax.plot([x,x],[-.38,1.36],ls='--',lw=.8,color=TEAL)
    def dim(a,b,label,xy):
        ax.annotate('',xy=a,xytext=b,arrowprops=dict(arrowstyle='<->',color=TEAL,lw=1.2))
        ax.text(*xy,label,ha='center',va='center',color=TEAL,fontsize=10,
                bbox=dict(facecolor='white',edgecolor='none',pad=1))
    dim((-1.65,-.72),(1.65,-.72),'3.30 m trial width',(0,-.81))
    dim((-1.2,1.56),(0,1.56),'1.20 m',(-.6,1.67))
    dim((0,1.56),(1.2,1.56),'1.20 m',(.6,1.67))
    dim((2.18,0),(2.18,1.4),'1.40 m', (2.43,.7))
    ax.text(-1.65,-.48,'0.45 m edge offset to outer girder axis',fontsize=9,color=NAVY)
    ax.set(xlim=(-2.5,2.85),ylim=(2.05,-1.05),aspect='equal'); ax.set_axis_off()
    fig.text(.07,.13,'Assumed slab 0.20 m; girder depth 1.20 m; top and bottom flanges 0.75 m wide.',
             color=NAVY,fontsize=10)
    fig.text(.07,.095,'Usable carriageway, parapets, utilities, crossfall and actual girder spacing require verification.',
             color=NAVY,fontsize=9)
    return fig

def transects():
    fig=plt.figure(figsize=(11,8.5)); heading(fig,'River investigation sections',
        'Illustrative section locations on Layout2. No river-bed surface has been inferred.')
    ax=fig.add_axes([.07,.20,.86,.62]); base_crop(ax,(255,255,525,500))
    u=np.array([70.,77.]); u=u/np.linalg.norm(u); v=np.array([-u[1],u[0]])
    for offset,label in [(-10,'B–B'),(0,'A–A'),(10,'C–C')]:
        mid=CENTER+u*offset/K
        a=mid-v*10/K; b=mid+v*10/K
        ax.plot([a[0],b[0]],[a[1],b[1]],color=TEAL if offset==0 else RUST,
                lw=2 if offset==0 else 1.5,ls='-' if offset==0 else '--')
        ax.text(a[0]+1,a[1]-2,label,color=NAVY,fontsize=10,weight='bold',
                bbox=dict(facecolor='white',alpha=.9,edgecolor='none'))
    fig.text(.07,.14,'A–A  /  crossing vicinity     B–B and C–C  /  illustrative offsets of 10 m',
             color=NAVY,fontsize=10)
    fig.text(.07,.095,'Confirm section alignment, extent, flow direction and surveyed bed and bank points with the survey team.',
             color=NAVY,fontsize=9)
    return fig

def summary():
    fig=plt.figure(figsize=(11,8.5)); heading(fig,'Structural screening summary',
        'Trial interior girder only. Values use assumed R10 loads with a revised 1.20 m strip.')
    with (HERE/'trial_screen.csv').open() as f: rows=list(csv.DictReader(f))
    ax=fig.add_axes([.09,.32,.82,.48]); ax.set_axis_off()
    data=[[f"{float(r['span_m']):g}",f"{float(r['assumed_live_share']):.0%}",
           f"{float(r['trial_midspan_Mu_kNm']):,.1f}",f"{float(r['trial_support_Vu_kN']):,.1f}",
           f"{float(r['model_phi_Mn_kNm']):,.1f}" if r['model_phi_Mn_kNm'] else '—'] for r in rows]
    t=ax.table(cellText=data,colLabels=['Span (m)','Live share','Mu (kN m)','Vu (kN)','Model φMn (kN m)'],
               loc='center',cellLoc='center',colWidths=[.15,.15,.21,.18,.31])
    t.auto_set_font_size(False); t.set_fontsize(10); t.scale(1,1.8)
    for (r,c),cell in t.get_celld().items():
        cell.set_edgecolor('white')
        cell.set_facecolor(NAVY if r==0 else ('#edf4f5' if r%2 else '#f6f8fa'))
        if r==0: cell.set_text_props(color='white',weight='bold')
    fig.text(.09,.23,'The model φMn uses a trial material law and factor. It is not a verified design resistance.',
             color=NAVY,fontsize=10)
    fig.text(.09,.19,'Some 25 m cases exceed the model value. Shear resistance and detailing remain open.',
             color=NAVY,fontsize=10)
    fig.text(.09,.15,'The three spans and live-load shares are scenarios. No span has been selected for construction.',
             color=RED,fontsize=10)
    return fig

def main():
    pages=[('general_arrangement.png',plan()),('longitudinal_profile.svg',elevation()),
           ('trial_transverse_section.svg',section()),('river_sections.png',transects()),
           ('structural_summary.svg',summary())]
    with PdfPages(HERE/'Maraval_R32_Concept_Review.pdf') as pdf:
        for name,fig in pages:
            fig.savefig(HERE/name,dpi=170,facecolor='white')
            pdf.savefig(fig,facecolor='white')
            plt.close(fig)

if __name__=='__main__': main()
