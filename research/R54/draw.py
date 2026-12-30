"""Rebuild the public atlas entirely from the station summaries and local cell footprints."""
from pathlib import Path
import csv, json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap,Normalize
from matplotlib.collections import PolyCollection
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
import matplotlib.patheffects as pe
import numpy as np
P=Path(__file__).resolve().parent
def read(name):
    with (P/'data'/(name+'.csv')).open() as f:return list(csv.DictReader(f))
summary=read('summary');runs=read('cell_runs');lines=read('local_axes');cells=read('cell_footprints')
def line(key):
    return np.array([[float(s[k]) for k in ['station_m','east_local_m','north_local_m']] for s in lines if s['profile']==key])
ink='#112f40';blue='#105da4';amber='#b64c10';green='#006b61';grey='#456070';light='#d9e3e7';white='#ffffff'
plt.rcParams.update({'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,
    'axes.spines.left':False,'axes.spines.bottom':False,'axes.labelcolor':ink,'text.color':ink,'xtick.color':grey,'ytick.color':grey,
    'font.size':10,'axes.axisbelow':True,'pdf.fonttype':42})
def txt(f,x,y,s,sz=10,col=ink,bold=False,align='left',**kw):
    f.text(x,y,s,fontsize=sz,color=col,ha=align,fontweight='bold' if bold else 'normal',**kw)
def sheet(page,title,sub):
    f=plt.figure(figsize=(12.4,8.77))
    txt(f,.051,.948,'MARAVAL    /    WTP ACCESS BRIDGE      •      SATELLITE SURFACE PROFILES',10,green,True)
    txt(f,.949,.948,'R54     /     0'+str(page)+'   OF   04',10,grey,True,'right')
    txt(f,.049,.883,title,25,ink,True)
    txt(f,.051,.842,sub,11.1,grey)
    f.add_artist(Line2D([.05,.95],[.100,.100],transform=f.transFigure,color=light,lw=1.1))
    txt(f,.051,.07,'RESEARCH ONLY     /     GLO-30 includes trees and structures. Survey the channel, road and structures before design use.',9.2,ink,True)
    txt(f,.051,.039,'produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.',6.9,grey)
    return f
def emit(f,pdf,name):
    pdf.savefig(f)
    f.savefig(P/(name+'.png'),dpi=170,facecolor='white')
    plt.close(f)
def plan(pdf):
    f=sheet(1,'Where the profiles were sampled','The mapped river and access road meet at station 0. All distances are local grid metres from that intersection.')
    ax=f.add_axes([.053,.217,.568,.578]);ax.set_aspect('equal')
    cm=LinearSegmentedColormap.from_list('land',['#cae7e2','#efefd5','#e1cd99','#bd8f5e','#805637'])
    vals=[float(a['surface_m']) for a in cells]
    polys=[[(float(a['x'+str(i)]),float(a['y'+str(i)])) for i in range(4)] for a in cells]
    mesh=PolyCollection(polys,cmap=cm,norm=Normalize(40,145),edgecolors='#ffffff70',linewidth=.4)
    mesh.set_array(np.array(vals));ax.add_collection(mesh)
    ax.set(xlim=(-276,276),ylim=(-188,188),xticks=[-200,-100,0,100,200],yticks=[-150,-75,0,75,150])
    ax.tick_params(length=0,labelsize=8,pad=4);ax.set_xlabel('Local easting (m)',fontsize=9);ax.set_ylabel('Local northing (m)',fontsize=9)
    for j,k in enumerate(['XS-180','XS-090','XS+000','XS+090','XS+180']):
        s,x,y=line(k).T
        ax.plot(x,y,lw=1.4,ls=(0,(4,2)),color=ink)
        ax.plot(x[[0,-1]],y[[0,-1]],'o',ms=3,color=ink)
        n=[0,0,-1,-1,-1][j]
        dx,dy=[(-2,-12),(0,-12),(15,5),(0,10),(0,10)][j]
        ax.annotate('T'+str(j+1),(x[n],y[n]),xytext=(dx,dy),textcoords='offset points',ha='center',va='center',
                    color=white,fontsize=8.5,fontweight='bold',bbox=dict(facecolor=ink,edgecolor='none',pad=2.4))
    for k,c in [('river',blue),('road',amber)]:
        s,x,y=line(k).T
        ax.plot(x,y,color=c,lw=2.6,path_effects=[pe.Stroke(linewidth=4.5,foreground='white'),pe.Normal()])
        for n,lab,offset in ([(0,'−300 m',(10,0)),(-1,'+300 m',(0,-11))] if k=='river' else [(0,'Road start',(-8,-14)),(-1,'Road end',(7,4))]):
            ax.annotate(lab,(x[n],y[n]),xytext=offset,textcoords='offset points',ha='left',color=c,fontsize=8.2,
                        fontweight='bold',path_effects=[pe.withStroke(linewidth=2.8,foreground='white')])
    ax.scatter(0,0,marker='o',zorder=9,facecolor='white',edgecolor=ink,s=83,lw=1.6)
    ax.scatter(0,0,marker='o',zorder=10,color=ink,s=13)
    ax.annotate('',xy=(-246,150),xytext=(-246,108),arrowprops=dict(arrowstyle='-|>',lw=1.6,color=ink))
    ax.text(-246,155,'Grid N',va='bottom',ha='center',fontsize=8,fontweight='bold')
    ax.plot([129,229],[-155,-155],color=ink,lw=3);ax.text(179,-147,'100 m',ha='center',fontsize=8)
    cax=f.add_axes([.106,.156,.46,.012])
    cb=f.colorbar(mesh,cax=cax,orientation='horizontal',extend='both',ticks=[40,60,80,100,120,140]);cb.outline.set_visible(False);cb.ax.tick_params(length=0,labelsize=8,pad=2)
    txt(f,.65,.769,'PROFILE KEY',10,green,True)
    for y,c,lab,ls in [(.725,blue,'River axis     600 m','-'),(.682,amber,'Road trace     235.7 m','-'),(.639,ink,'T1–T5     240 m each','--')]:
        f.add_artist(Line2D([.65,.693],[y+.005]*2,transform=f.transFigure,color=c,lw=2.2,ls=ls));txt(f,.705,y,lab,10.6,ink,True)
    txt(f,.65,.569,'How to read this map',13,ink,True)
    txt(f,.65,.527,'The colour scale shows surface height in',10.2,grey)
    txt(f,.65,.495,'metres relative to EGM2008. The cells',10.2,grey)
    txt(f,.65,.463,'show the GLO-30 raster grid.',10.2,grey)
    txt(f,.65,.407,'T1 to T5 follow increasing river station.',10.2,grey)
    txt(f,.65,.375,'The lines cross one another on the bends.',10.2,grey)
    txt(f,.65,.343,'They are terrain samples only.',10.2,grey)
    txt(f,.65,.274,'Registration check',13,ink,True)
    txt(f,.65,.231,'A 14.7 m straight link joins two river',10.2,grey)
    txt(f,.65,.199,'strokes near the bridge symbol. The origin',10.2,grey)
    txt(f,.65,.167,'is 2.4 m from the earlier R37 map anchor.',10.2,grey)
    emit(f,pdf,'01_plan')
def chart(ax,key,c,limits,xt,yt,env=False):
    v=[d for d in runs if d['profile']==key]
    def arr(k):return np.array([float(x[k]) for x in v])
    edges=np.r_[arr('from_m'),float(v[-1]['to_m'])]
    ax.grid(axis='y',color=light,lw=.7)
    ax.set(xlim=(edges[0],edges[-1]),ylim=limits,xticks=xt,yticks=yt)
    ax.tick_params(length=0,pad=5,labelsize=8.7)
    if env:
        ax.stairs(arr('local_max_m'),edges,baseline=arr('local_min_m'),fill=True,color='#dce8e8',zorder=1)
    else:
        ax.stairs(arr('surface_EGM2008_m'),edges,baseline=limits[0],color='#d9eee9',fill=True)
    ax.stairs(arr('surface_EGM2008_m'),edges,baseline=None,lw=1.8,color=c,zorder=3)
    ax.axvline(0,ls='--',lw=1,color=ink,zorder=2)
    z=next(float(x['at_zero_m']) for x in summary if x['profile']==key)
    ax.scatter([0],[z],s=43,facecolor=ink,edgecolor='white',linewidth=1,zorder=5)
    return edges
def longs(pdf):
    f=sheet(2,'Surface profiles along the river and road','Steps show heights of sampled cells (m EGM2008). Shading spans the centre pixel and its eight neighbours, a local relief check.')
    for k,y,c,title,xt,n in [('river',.56,blue,'River axis',np.arange(-300,301,60),25),('road',.223,amber,'Access road',np.arange(-120,101,20),11)]:
        txt(f,.085,y+.205,title,14,c,True)
        txt(f,.94,y+.205,f'{n} distinct cells',10,grey,True,'right')
        ax=f.add_axes([.085,y,.855,.179])
        v=[float(d['local_max_m']) for d in runs if d['profile']==k];m=np.ceil(max(v)/10)*10
        chart(ax,k,c,(40,m+3),xt,np.arange(40,m+1,20 if m>95 else 10),True)
        ax.set_ylabel('EGM2008 (m)',fontsize=9,labelpad=6)
        ax.set_xlabel('Station from crossing (m)',fontsize=9,labelpad=4)
        ax.annotate('51.2 m',(0,51.215),xytext=(10,15),textcoords='offset points',fontsize=9,weight='bold',path_effects=[pe.withStroke(linewidth=3,foreground='white')])
    txt(f,.085,.126,'At station 0 the nine cells span 51.0–69.7 m. This spread measures local relief. It gives no accuracy estimate for the crossing.',9.7,ink,True)
    emit(f,pdf,'02_longitudinal')
def slices(pdf):
    f=sheet(3,'Five terrain cross-sections','Each line runs 120 m either side of the mapped river. Positive offsets lie to the right when following increasing river station.')
    for j,d in enumerate(summary[2:]):
        x=.086+(j%2)*.46;y=.638-(j//2)*.209
        label='Crossing' if j==2 else 'River station '+str(int(d['profile'][2:])).replace('-','−')+' m'
        if j>2: label=label.replace('station ','station +')
        txt(f,x,y+.139,('T'+str(j+1)+'    '+label),11.2,green,True)
        txt(f,x+.393,y+.139,d['distinct_cells']+' cells',9,grey,False,'right')
        ax=f.add_axes([x,y,.393,.122])
        chart(ax,d['profile'],green,(40,110),[-120,-60,0,60,120],[40,60,80,100])
        if not j%2:ax.set_ylabel('EGM2008 (m)',fontsize=8.5)
        if j in [3,4]:ax.set_xlabel('Offset from river axis (m)',fontsize=9)
    txt(f,.545,.357,'What the 20 m trial can resolve',12,ink,True)
    txt(f,.545,.316,'The central 20 m of T3 touches just two cells.',10.2,grey)
    txt(f,.545,.284,'A surface step here cannot define a bank, bed,',10.2,grey)
    txt(f,.545,.252,'deck or flood level. A surveyed cross-section',10.2,grey)
    txt(f,.545,.220,'tied to a common benchmark is still needed.',10.2,grey)
    txt(f,.086,.128,'All plots use the same vertical range. The dot marks the axis. Offset direction is geometric and does not imply flow direction.',9.3,ink,True)
    emit(f,pdf,'03_sections')
def detail(pdf):
    from resolution import axis, polygon, intervals
    f=sheet(4,'How much detail can 20 metres capture?',
            'Each panel shows the same 20 m part of T3 over the original grid. Only the position of the line changes.')
    examples=[(-5,0,'Move 5 m west'),(0,0,'Mapped position'),(0,5,'Move 5 m north')]
    mesh={d['cell']:polygon(d) for d in cells}
    heights={d['cell']:float(d['surface_m']) for d in cells}
    tint={'17-17':'#cce9e6','18-17':'#e2efdb','17-16':'#eee2c7','18-16':'#e1bf91'}
    entries=read('registration_trials')
    for j,(dx,dy,label) in enumerate(examples):
        loc=.065+j*.306
        trial=next(row for row in entries if row['profile']=='XS+000' and
                    int(row['east_shift_m'])==dx and int(row['north_shift_m'])==dy)
        count=int(trial['distinct_cells'])
        txt(f,loc,.768,label,13,green,True)
        ax=f.add_axes([loc,.377,.263,.363])
        for k,c in tint.items():
            a=np.array(mesh[k])
            ax.fill(*a.T,facecolor=c,edgecolor=white,linewidth=1.1)
            ax.text(-10 if k.startswith('17') else 12,16 if k.endswith('16') else -12.5,
                    f'{heights[k]:.1f} m',ha='center',fontsize=9,color=ink)
        a=line('XS+000')
        runs_detail=intervals(axis('XS+000'),mesh,(dx,dy))
        assert count==len({k for _,_,k in runs_detail})
        xx,yy=a[-1,1:]/120*10
        ax.plot([dx-xx,dx+xx],[dy-yy,dy+yy],color=ink,lw=3,marker='o',ms=5,zorder=3)
        for (_,s,k),(_,_,k2) in zip(runs_detail,runs_detail[1:]):
            if k==k2:continue
            ax.scatter(dx+s*xx/10,dy+s*yy/10,s=48,zorder=4,edgecolor='white',facecolor=amber,lw=1)
        ax.set(aspect='equal',xlim=(-19,21),ylim=(-16,23),xticks=[-15,0,15],yticks=[-10,0,10,20])
        ax.tick_params(labelsize=8,length=0)
        if j==0:ax.set_ylabel('Local northing (m)',fontsize=9)
        ax.set_xlabel('Local easting (m)',fontsize=9)
        txt(f,loc,.285,f"{count} cell"+('' if count==1 else 's')+f"    /    {float(trial['surface_spread_m']):.2f} m spread",11.5,ink,True)
    txt(f,.064,.222,'Orange dots mark grid boundaries along the line. Spread is the highest sampled surface minus the lowest (m EGM2008).',10.1,grey)
    txt(f,.064,.181,'The 5 m shifts are illustrative. They give no estimate of actual map error. A shift can include part of a much higher cell.',10.1,grey)
    txt(f,.064,.135,'Before sizing the opening, tie the bed, bank breaks, road and bridge levels to one surveyed benchmark.',10.5,ink,True)
    emit(f,pdf,'04_resolution')

if __name__=='__main__':
    with PdfPages(P/'Maraval_R54_Satellite_Profiles.pdf',metadata={'Title':'Maraval | Satellite surface profiles, R54','CreationDate':None}) as pdf:
        plan(pdf);longs(pdf);slices(pdf);detail(pdf)
