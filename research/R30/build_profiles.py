"""Generate provisional label-projection profiles from digitised PDF annotations.
Requires matplotlib. No survey coordinates or river-bed levels are inferred.
"""
import csv
import json
import math
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

ROOT = Path(__file__).resolve().parent
# Displayed PDF points, measured from top left after page rotation.
# Approximate centre of visible road edges and river banks in Layout2.
AXES = {
    "road": [(219.3,404.1),(267.5,380.1),(338.3,373.2),(422.7,363.2),
             (475.0,355.3),(556.4,340.6),(632.6,341.0),(671.9,336.5),
             (705.2,324.7),(762.2,301.3),(863.6,280.3)],
    "river": [(275.4,274.6),(335.3,329.3),(378.0,366.7),
              (447.6,444.1),(518.0,484.8)]
}
# Manually selected labels near each alignment. These are not surveyed points.
IDS = {"road": [0,1,2,3,4,5,7,15,16,19,20,21,22,24,23],
       "river": [13,12,14,10,9,8]}
M_PER_PT = 500 * 0.0254 / 72

def project(point, axis):
    best = None
    length = 0.0
    for a,b in zip(axis,axis[1:]):
        dx,dy=b[0]-a[0],b[1]-a[1]
        seg=math.hypot(dx,dy)
        t=max(0.0,min(1.0,((point[0]-a[0])*dx+(point[1]-a[1])*dy)/(seg*seg)))
        q=(a[0]+t*dx,a[1]+t*dy)
        dist=math.dist(point,q)
        candidate=(dist,(length+t*seg)*M_PER_PT,q)
        if best is None or dist < best[0]:
            best=candidate
        length += seg
    return best[1],best[0]*M_PER_PT,best[2]

def main():
    with (ROOT/'label_observations.csv').open() as f:
        observations={int(r['label_id']): r for r in csv.DictReader(f)}
    for r in observations.values():
        r['point']=(float(r['page_x_pt']),float(r['page_y_pt']))
        r['level']=float(r['printed_level_m'])
    results={}
    for name,ids in IDS.items():
        rows=[]
        for i in ids:
            r=observations[i]
            station,offset,q=project(r['point'],AXES[name])
            rows.append(dict(label_id=i,station_m=round(station,3),
                             label_offset_m=round(offset,3),
                             printed_level_m=r['level'],
                             projected_x_pt=round(q[0],3),projected_y_pt=round(q[1],3)))
        rows.sort(key=lambda r:r['station_m'])
        results[name]=rows
        with (ROOT/(name+'_label_profile.csv')).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    navy='#17304b'
    teal='#007e83'
    orange='#bc6128'
    def heading(fig,title,sub):
        fig.text(.075,.945,'MARAVAL WTP  /  R30',color=teal,weight='bold',fontsize=11)
        fig.text(.075,.895,title,color=navy,weight='bold',fontsize=20)
        fig.text(.075,.852,sub,color=navy,fontsize=10)
        fig.text(.075,.035,'PRELIMINARY  •  Label positions are text proxies. Datum unconfirmed. Not for design or construction.',
                 color='#8c421c',fontsize=9)
    figs=[]
    fig=plt.figure(figsize=(11,8.5),facecolor='white')
    heading(fig,'Plan reference and alignments','Approximate axes digitised from Layout2; coordinates are PDF page points.')
    ax=fig.add_axes([.09,.18,.81,.62])
    for name,color in [('road',teal),('river',orange)]:
        pts=AXES[name]
        ax.plot(*zip(*pts),color=color,lw=2,label=name.capitalize()+' reference axis')
        ax.scatter([observations[i]['point'][0] for i in IDS[name]],
                   [observations[i]['point'][1] for i in IDS[name]],s=18,color=color,alpha=.8)
    for i,r in observations.items():
        x,y=r['point']
        ax.annotate(str(i),(x,y),xytext=(3,3),textcoords='offset points',fontsize=8,color=navy)
    ax.set_aspect('equal')
    ax.invert_yaxis()
    ax.set_xlabel('Displayed page x (pt)')
    ax.set_ylabel('Displayed page y (pt)')
    ax.grid(alpha=.18)
    ax.legend(loc='lower right',fontsize=9)
    fig.text(.09,.105,'Dots mark centres of printed labels, not surveyed point locations. Numbers are label IDs.',color=navy)
    fig.text(.09,.078,'Scale assumption for distances: 1:500 at the PDF page size (17 × 11 in).',color=navy)
    figs.append(('01_plan_reference.png',fig))
    for name,color,title in [('road',teal,'Access road — label profile'),('river',orange,'River corridor — label profile')]:
        fig=plt.figure(figsize=(11,8.5),facecolor='white')
        heading(fig,title,'Projected annotation levels along an approximate reference axis.')
        ax=fig.add_axes([.11,.27,.79,.49])
        rows=results[name]
        for j,r in enumerate(rows):
            x,y=r['station_m'],r['printed_level_m']
            ax.scatter(x,y,color=color,s=45,zorder=3)
            placements = {0:(-10,22),1:(-10,-27),2:(12,21),3:(12,-25),
                          4:(-15,23),5:(-5,-28),7:(18,18),15:(10,-25),
                          16:(0,18),19:(0,-23),20:(-22,20),21:(18,-24),
                          22:(12,-25),24:(-20,22),23:(0,18),
                          13:(0,18),12:(15,-23),14:(-18,20),
                          10:(0,-23),9:(0,18),8:(0,-23)}
            ax.annotate(str(r['label_id'])+'  /  '+str(y),(x,y),
                        xytext=placements[r['label_id']],textcoords='offset points',
                        fontsize=8,ha='center',color=navy,
                        arrowprops={'arrowstyle':'-','color':color,'lw':.55})
        ax.set_xlabel('Approximate distance along reference axis (m)')
        ax.set_ylabel('Printed level (m; datum unknown)')
        ax.margins(x=.07,y=.23)
        ax.grid(alpha=.22)
        fig.text(.11,.17,'Each mark is label ID / printed level. No ground surface is interpolated.',color=navy)
        note=('Labels may refer to opposite road edges or nearby features.' if name=='road'
              else 'These labels are near the river corridor; their bed or bank meaning is unverified.')
        fig.text(.11,.135,note,color=navy)
        fig.text(.11,.10,'Stationing begins at the first reference-axis vertex. Offset distances are in the CSV.',color=navy)
        figs.append(('02_road_profile.png' if name=='road' else '03_river_profile.png',fig))
    with PdfPages(ROOT/'Maraval_R30_Preliminary_Profiles.pdf') as pdf:
        for filename,fig in figs:
            fig.savefig(ROOT/filename,dpi=160)
            pdf.savefig(fig)
            plt.close(fig)
    (ROOT/'reference_axes.json').write_text(json.dumps(
        {'coordinate_system':'displayed Layout2 PDF points, top-left origin',
         'metres_per_point':M_PER_PT,'axes':AXES},indent=2))

if __name__=='__main__':
    main()
