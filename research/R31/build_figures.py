"""Build R31 figures from supplied PDFs and the R30 digitisation.
Usage: python build_figures.py --layout PATH --context PATH
Requires pymupdf, pillow, matplotlib. Source PDFs are not redistributed.
"""
import argparse
import csv
import json
from pathlib import Path
import fitz
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

HERE = Path(__file__).resolve().parent
R30 = HERE.parent / 'R30'
NAVY, TEAL, RUST = '#17304b', '#007e83', '#b75e28'

def pdf_image(path, scale=2):
    with fitz.open(path) as doc:
        pix = doc[0].get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False)
        return Image.frombytes('RGB', (pix.width, pix.height), pix.samples)

def save_fig(fig, name):
    fig.savefig(HERE / name, dpi=170, bbox_inches='tight', facecolor='white')
    plt.close(fig)

def drawing(layout, context):
    # Crop in displayed page coordinates, after PDF rotation.
    im = pdf_image(layout, 3)
    if im.size != (3672, 2376):
        raise ValueError('Layout PDF page size differs from R30 displayed page size')
    x0, y0, x1, y1 = 200, 250, 880, 515
    crop = im.crop((3*x0, 3*y0, 3*x1, 3*y1))
    axes = json.loads((R30 / 'reference_axes.json').read_text())['axes']
    fig, ax = plt.subplots(figsize=(14, 6.6))
    ax.imshow(crop, extent=(x0,x1,y1,y0))
    for name, color in [('road',TEAL),('river',RUST)]:
        xs,ys=zip(*axes[name])
        ax.plot(xs,ys,color=color,lw=2.4,alpha=.85,label=name.capitalize()+' reference axis')
    ax.set(xlim=(x0,x1),ylim=(y1,y0))
    ax.set_axis_off()
    ax.legend(loc='lower right',framealpha=.95,fontsize=10)
    fig.suptitle('Layout2 — original plan with approximate reference axes',fontsize=17,color=NAVY)
    fig.text(.06,.035,'Source: supplied Layout2, sheet 1. Axes are approximate; the drawing datum is unconfirmed.',fontsize=10,color=NAVY)
    fig.subplots_adjust(bottom=.10,top=.91,left=.03,right=.97)
    save_fig(fig,'drawing_overlay.png')
    ctx=pdf_image(context,1.8)
    ctx.save(HERE/'location_context.png',optimize=True)

def profiles():
    fig,axs=plt.subplots(2,1,figsize=(12,8.5),layout='constrained')
    for ax,name,color in zip(axs,('road','river'),(TEAL,RUST)):
        with (R30/(name+'_label_profile.csv')).open() as f:
            rows=list(csv.DictReader(f))
        xs=[float(r['station_m']) for r in rows]
        ys=[float(r['printed_level_m']) for r in rows]
        ax.scatter(xs,ys,s=36,color=color,zorder=3)
        for j,(x,y,r) in enumerate(zip(xs,ys,rows)):
            ax.annotate(r['label_id'],(x,y),xytext=(0,8 if j%2==0 else -14),
                        textcoords='offset points',ha='center',fontsize=8,color=NAVY)
        ax.set_title(name.capitalize()+' corridor — printed label projections',loc='left',color=NAVY)
        ax.set_xlabel('Approximate reference-axis distance (m)')
        ax.set_ylabel('Printed level (m)')
        ax.grid(alpha=.22)
        ax.margins(x=.06,y=.22)
    fig.suptitle('Drawing-derived profiles  /  label IDs shown',color=NAVY,fontsize=17)
    save_fig(fig,'profiles.svg')

def section():
    fig,ax=plt.subplots(figsize=(8,5))
    color='#cbdde3'
    for x,y,w,h in [(-.375,0,.75,.2),(-.075,.2,.15,.75),(-.375,.95,.75,.25)]:
        ax.add_patch(Rectangle((x,y),w,h,facecolor=color,edgecolor=NAVY,lw=1.5))
    ax.add_patch(Rectangle((-.75,-.2),1.5,.2,fill=False,edgecolor=TEAL,lw=2,linestyle='--'))
    ax.annotate('',xy=(.56,0),xytext=(.56,1.2),arrowprops=dict(arrowstyle='<->',color=NAVY))
    ax.text(.59,.6,'1.20 m\ntrial depth',va='center',color=NAVY)
    ax.annotate('',xy=(-.375,1.34),xytext=(.375,1.34),arrowprops=dict(arrowstyle='<->',color=NAVY))
    ax.text(0,1.39,'0.75 m bottom flange',ha='center',color=NAVY)
    ax.text(-.81,-.10,'0.20 m slab',ha='right',va='center',color=TEAL)
    ax.text(-.14,.58,'0.15 m web',ha='right',va='center',color=NAVY)
    ax.set(xlim=(-1.4,1.25),ylim=(1.6,-.43),aspect='equal')
    ax.set_axis_off()
    ax.set_title('Trial girder section  /  R10 assumptions',color=NAVY,fontsize=15)
    fig.text(.1,.03,'Dashed slab width is an assumed effective width. Reinforcement is unspecified.',color=NAVY,fontsize=9)
    save_fig(fig,'trial_section.svg')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--layout',required=True,type=Path)
    parser.add_argument('--context',required=True,type=Path)
    a=parser.parse_args()
    drawing(a.layout,a.context)
    profiles()
    section()
