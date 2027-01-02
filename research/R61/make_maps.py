"""Maps in the published R54 local coordinate frame. No surveyed locations implied."""
import os
os.environ['MPLBACKEND']='Agg'
from pathlib import Path
import numpy as np,pandas as pd,matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from matplotlib.collections import PolyCollection
from matplotlib.colors import Normalize
ROOT=Path(__file__).resolve().parent;D=ROOT/'input/satellite';F=ROOT/'figures'
a=pd.read_csv(D/'local_axes.csv');cells=pd.read_csv(D/'cell_footprints.csv')
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,
 'axes.spines.right':False,'svg.fonttype':'none','pdf.fonttype':42})
def save(fig,name):
 fig.tight_layout(pad=1.1)
 for ext in ['pdf','svg','png','tiff']:
  kw={'dpi':600 if ext=='tiff' else 300}
  if ext=='tiff':kw['pil_kwargs']={'compression':'tiff_lzw'}
  fig.savefig(F/(name+'.'+ext),**kw)
 plt.close(fig)
def line(ax,name,**kw):
 p=a[a.profile==name].sort_values('station_m')
 ax.plot(p.east_local_m,p.north_local_m,**kw)
def mesh(ax):
 polys=[[(r[f'x{i}'],r[f'y{i}']) for i in range(4)] for _,r in cells.iterrows()]
 col=PolyCollection(polys,array=cells.surface_m.to_numpy(),cmap='viridis',
  norm=Normalize(45,110,clip=True),edgecolors='#666666',linewidths=.35)
 ax.add_collection(col)
 return col
def axes(ax):
 ax.set_aspect('equal');ax.set_xlabel('Local east (m)');ax.set_ylabel('Local north (m)')
 ax.grid(alpha=.18)
fig,ax=plt.subplots(figsize=(5.8,5.3))
line(ax,'river',color='#17628D',lw=2,label='Mapped river trace')
line(ax,'road',color='#B65C31',lw=2,label='Mapped road trace')
for name in ['XS-180','XS-090','XS+000','XS+090','XS+180']:
 line(ax,name,color='#087F83',lw=1,ls='--',label='Terrain transect' if name=='XS-180' else None)
 p=a[a.profile==name].sort_values('station_m').iloc[-1]
 offset={'XS-180':(-31,-12),'XS-090':(5,-11),'XS+000':(5,6),'XS+090':(3,3),'XS+180':(3,3)}[name]
 ax.annotate(name.replace('XS','T'),(p.east_local_m,p.north_local_m),fontsize=7,xytext=offset,textcoords='offset points')
ax.scatter([0],[0],color='#222',s=18,zorder=5,label='Mapped intersection')
axes(ax);ax.legend(loc='upper center',bbox_to_anchor=(.5,-.18),ncol=2,frameon=False);save(fig,'Map01_corridor')
fig,ax=plt.subplots(figsize=(5.8,4.7))
col=mesh(ax);line(ax,'river',color='#17628D',lw=2,label='River trace')
line(ax,'road',color='#B65C31',lw=2,label='Road trace')
p=a[a.profile=='XS+000'].sort_values('station_m')
s=np.linspace(-10,10,30)
ax.plot(np.interp(s,p.station_m,p.east_local_m),np.interp(s,p.station_m,p.north_local_m),
 color='#702A72',lw=3,label='Central 20 m test')
ax.scatter([0],[0],s=18,color='#222',zorder=5)
ax.set_xlim(-65,65);ax.set_ylim(-65,65);axes(ax)
ax.legend(loc='upper left',frameon=True,fontsize=7)
fig.colorbar(col,ax=ax,shrink=.75,label='GLO-30 surface height (m, EGM2008)',extend='max')
save(fig,'Map02_crossing_grid')
