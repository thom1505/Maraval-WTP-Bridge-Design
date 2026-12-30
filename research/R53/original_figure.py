from pathlib import Path
import numpy as np, pandas as pd
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
p=Path(__file__).resolve().parent/'results'/'R52'
w=pd.read_csv(p/'widths.csv')
teal='#006b68';navy='#15384a';gold='#bf4917'
plt.rcParams.update({'font.size':11,'font.family':'DejaVu Sans','axes.spines.right':False,'axes.spines.left':False,'axes.spines.top':False,'axes.spines.bottom':False,'axes.labelcolor':navy,'text.color':navy,'xtick.color':navy,'ytick.color':navy})
fig,axs=plt.subplots(1,2,figsize=(9.4,4.6),sharey=True)
fig.subplots_adjust(left=.1,bottom=.25,top=.865,right=.98,wspace=.09)
for ax,model,label in zip(axs,['et','rf'],['A    Extra Trees','B    Random Forest']):
 v=w[w.method==model]
 ax.set_title(label,loc='left',fontweight='bold',fontsize=13,pad=11)
 ax.axhspan(-.25,.25,color='#dfefec',zorder=0)
 for y in [-.25,.25]:
  ax.axhline(y,color='#749e99',ls='--',lw=.9,zorder=1)
 ax.axhline(0,color=navy,lw=1.05,zorder=1)
 ax.yaxis.grid(True,color='#d9e1e5',lw=.7,zorder=0)
 ax.set_axisbelow(True)
 for is_in,c,marker,sz in [(True,teal,'o',34),(False,gold,'D',40)]:
  s=v[(v['range']=='within')==is_in]
  ax.scatter(s.Q,s.error_m,color=c,s=sz,marker=marker,edgecolors='white',linewidths=.65,zorder=4,alpha=.9)
 ax.set(xticks=[0,200,400,600,800],xlim=(-20,820),yticks=[-.5,0,.5,1,1.5],ylim=(-.54,1.67))
 ax.tick_params(length=0,pad=5)
axs[0].set_ylabel('Width error (m)',labelpad=8)
fig.text(.54,.129,'Simulated peak discharge (m³/s)',ha='center')
fig.legend(handles=[Line2D([],[],ls='',marker='o',mec=teal,mfc=teal,label='Within training range'),Line2D([],[],ls='',marker='D',mec=gold,mfc=gold,label='Outside training range'),Patch(facecolor='#dfefec',edgecolor='#749e99',label='±0.25 m interval')],loc='lower center',bbox_to_anchor=(.531,.008),ncol=3,frameon=False,fontsize=10,columnspacing=1.5,handletextpad=.38)
fig.savefig(Path(__file__).resolve().parent/'figures'/'Fig1_original_errors.png',dpi=260,facecolor='white')
