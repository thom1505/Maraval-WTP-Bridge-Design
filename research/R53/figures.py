from pathlib import Path
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import MultipleLocator
import pandas as pd,numpy as np
ROOT=Path(__file__).resolve().parent
p=ROOT/'results'; out=ROOT/'figures';out.mkdir(exist_ok=True)
ink='#152f42';green='#006d67';orange='#ba491d';gray='#526979';grid='#d7e1e6'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'text.color':ink,'axes.labelcolor':ink,'xtick.color':ink,'ytick.color':ink,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.axisbelow':True,'pdf.fonttype':42})
def save(fig,name):
    fig.savefig(out/(name+'.png'),dpi=285,facecolor='white')
    fig.savefig(out/(name+'.pdf'),facecolor='white',metadata={'CreationDate':None})
    plt.close(fig)
fig,axs=plt.subplots(2,2,figsize=(8.35,6.4),sharex=True,sharey=True)
fig.subplots_adjust(left=.097,right=.985,top=.92,bottom=.174,wspace=.10,hspace=.31)
for ax,gn,title in zip(axs.flat,['U5','U2p5','U1','F7'],['A    5 m spacing  ·  4 widths','B    2.5 m spacing  ·  7 widths','C    1 m spacing  ·  16 widths','D    Focused  ·  7 widths']):
    d=pd.read_csv(p/(gn+'_primary.csv'))
    ax.set(xlim=(25.83,27.85),ylim=(25.7,29.02),xticks=[26,26.5,27,27.5],yticks=[26,27,28,29])
    ax.grid(lw=.65,color=grid)
    ax.tick_params(length=0,pad=4,labelsize=9)
    ax.set_title(title,loc='left',fontweight='bold',fontsize=10.7,pad=8)
    ax.plot([25.75,27.95],[25.75,27.95],ls=(0,(4,2)),color=gray,lw=1.25)
    for m,c,mm,sz in [('rf',orange,'s',26),('et',green,'o',24)]:
        v=d[d.model==m]
        ax.scatter(v.truth,v.estimate,s=sz,marker=mm,edgecolor='white',linewidth=.42,color=c,alpha=.92)
fig.text(.018,.55,'Predicted threshold width (m)',rotation=90,ha='center',va='center',fontsize=11)
fig.text(.54,.094,'Analytical threshold width (m)',ha='center',fontsize=11)
fig.legend(handles=[Line2D([],[],color=green,marker='o',ls='',label='Extra Trees'),Line2D([],[],color=orange,marker='s',ls='',label='Random Forest'),Line2D([],[],color=gray,lw=1.25,ls='--',label='Exact agreement')],loc='lower center',bbox_to_anchor=(.53,.005),ncol=3,frameon=False,columnspacing=1.6,handletextpad=.45)
save(fig,'Fig2_training_widths')
d=pd.read_csv(p/'hydraulic_states.csv').query('B==30')
fig,ax=plt.subplots(figsize=(8.35,5.15))
fig.subplots_adjust(left=.224,right=.859,top=.82,bottom=.145)
groups=[(.035,.005)]+[(n,s) for n in [.03,.045,.06] for s in [.001,.003,.006]]
ax.set(xlim=(7.8,30.6),ylim=(9.64,-.64),xticks=[10,15,20,25,30],yticks=[])
ax.tick_params(length=0,pad=5)
ax.axvspan(25,30,color='#e0f2ee',zorder=0)
ax.axvline(20,color=orange,ls='--',lw=1.45)
for xx in [10,15,25,30]:ax.axvline(xx,color=grid,lw=.65)
ax.axhspan(-.50,.50,xmin=-.32,xmax=1.16,facecolor=ink,alpha=.055,clip_on=False)
for j in [.5,3.5,6.5]:
    ax.plot([.025,.986],[.82-(j+.64)/10.28*.675]*2,transform=fig.transFigure,color=grid,clip_on=False,lw=.8)
for k,(n,s) in enumerate(groups):
    v=d[(d.n==n)&(d.S==s)]
    assert len(v)==36
    a,b=v.b_star.min(),v.b_star.max()
    c=ink if not k else green
    ax.plot([a,b],[k,k],color=c,lw=4,solid_capstyle='round')
    for x,t in [(a,a-.32),(b,b+.32)]:
        ax.text(t,k,f'{x:.2f}',ha=('right' if x==a else 'left'),va='center',fontsize=8.4,color=c,clip_on=False,bbox=dict(facecolor='white',edgecolor='none',alpha=.80,pad=.25))
    for xx,txt in [(-.23,f'{n:.3f}'),(-.094,f'{s:.3f}'),(1.12,str(int((v.m20_clear<0).sum())))]:
        ax.text(xx,k,txt,transform=ax.get_yaxis_transform(),va='center',ha='center',fontsize=9.5,fontweight='bold' if not k else 'normal')
for xx,txt in [(-.23,'n'),(-.094,'S'),(1.12,'Negative\nat 20 m')]:
    ax.text(xx,1.032,txt,transform=ax.transAxes,ha='center',va='bottom',fontweight='bold',fontsize=9.5)
ax.text(20,-1.02,'20 m trial',color=orange,ha='center',fontweight='bold',fontsize=9.5)
ax.text(27.5,-1.02,'Search interval',color=green,ha='center',fontweight='bold',fontsize=9.5)
ax.set_xlabel('Analytical threshold width (m)',labelpad=8)
save(fig,'Fig3_hydraulic_ranges')
