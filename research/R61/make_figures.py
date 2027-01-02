"""Publication figures from saved numeric results. Vector PDF/SVG and 600 dpi TIFF."""
import os
os.environ['MPLBACKEND']='Agg'
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parent
R=ROOT/'results';F=ROOT/'figures';F.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.labelsize':9,
 'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.8,
 'xtick.labelsize':8,'ytick.labelsize':8,'legend.fontsize':8,
 'svg.fonttype':'none','pdf.fonttype':42,'savefig.facecolor':'white'})
C=['#315A8A','#087F83','#B65C31','#666666','#753F78','#596B35']
def save(fig,name):
    fig.tight_layout(pad=1.2)
    for ext in ('pdf','svg','png','tiff'):
        kw={'dpi':600 if ext=='tiff' else 300}
        if ext=='tiff':kw['pil_kwargs']={'compression':'tiff_lzw'}
        fig.savefig(F/(name+'.'+ext),**kw)
    plt.close(fig)
def tag(ax,s):ax.text(-.12,1.04,s,transform=ax.transAxes,fontweight='bold',va='bottom')
# 1: common resolved cases, identical support
old=pd.read_csv(ROOT/'input/R60_threshold_predictions.csv')
new=pd.read_csv(R/'nominal_combined.csv')
v=pd.concat([old,new],ignore_index=True).pivot(index=['storm','case'],columns='model',values='error_m').dropna()
names=['combined_R53_style','physics_interp','et','rf']
fig,ax=plt.subplots(figsize=(5.6,3.1))
vals=[v[n].abs().mean() for n in names]
bars=ax.barh(range(4),vals,color=C[:4],height=.62)
ax.set_yticks(range(4),['Combined interpolation','Energy interpolation','Extra trees','Random forest'])
ax.invert_yaxis();ax.set_xscale('log');ax.set_xlim(.004,.85)
ax.set_xlabel('Mean absolute threshold error (m, log scale)')
for bar,x in zip(bars,vals):ax.text(x*1.09,bar.get_y()+bar.get_height()/2,f'{x:.3f}',va='center',fontsize=8)
ax.grid(axis='x',alpha=.2);ax.set_axisbelow(True)
save(fig,'Fig01_nominal_threshold')
# 2: matched native profiles and differences
p=pd.read_csv(R/'reconciled_profiles.csv')
fig,axs=plt.subplots(2,1,figsize=(6.6,4.7),sharex=True)
for ax,case,label in zip(axs,['B01','B02'],['a','b']):
    a=p[(p.case_id==case)&(p.boundary=='specified')]
    for fr,tr,col,ls in [('arithmetic','width',C[0],'-'),('arithmetic','velocity_sign',C[1],'--'),
                         ('average_conveyance','velocity_sign',C[2],'-.' )]:
        g=a[(a.friction==fr)&(a.transition==tr)].sort_values('river_station')
        ax.plot(g.river_station,g.error_native_m,color=col,ls=ls,lw=1.35,
          label={('arithmetic','width'):'Arithmetic / width rule',
          ('arithmetic','velocity_sign'):'Arithmetic / velocity sign',
          ('average_conveyance','velocity_sign'):'Average conveyance / velocity sign'}[(fr,tr)])
    ax.axhline(0,color='#666',lw=.65);ax.axvspan(290,310,color='#888',alpha=.1)
    ax.set_ylabel(case+' WSE error (m)');ax.grid(alpha=.18);tag(ax,label)
axs[0].legend(loc='best',frameon=False)
axs[-1].set_xlabel('Synthetic river station (m)');axs[-1].set_xlim(600,0)
save(fig,'Fig02_native_reconciliation')
# 3: stress test errors and resolution
s=pd.read_csv(R/'transfer_summary.csv')
names=['adaptive_combined','fixed_combined','fixed_et','fixed_rf','augmented_et','augmented_rf']
labels=['Adaptive interpolation','Fixed interpolation','Fixed extra trees','Fixed random forest',
        'Augmented extra trees','Augmented random forest']
fig,axs=plt.subplots(1,2,figsize=(8.0,3.5),sharey=True)
for ax,domain,letter in zip(axs,['interior','exterior'],['a','b']):
    sub=s[s.domain==domain].set_index('model')
    for i,n in enumerate(names):
        r=sub.loc[n];ax.barh(i,r.mae_m,color=C[i],height=.62)
        ax.text(r.mae_m*1.10,i,f'{int(r.resolved)}/{int(r.trials)}',va='center',fontsize=7)
    ax.set_xscale('log');ax.set_xlim(.015,35);ax.set_title(domain.capitalize()+' parameter pairs')
    ax.grid(axis='x',alpha=.2);ax.set_axisbelow(True);tag(ax,letter)
    ax.set_xlabel('Threshold MAE (m, log scale)')
axs[0].set_yticks(range(len(names)),labels);axs[0].invert_yaxis()
save(fig,'Fig03_parameter_transfer')
# 4: original reconstructed residuals at transitions
e=pd.read_csv(R/'energy_pairs.csv')
fig,ax=plt.subplots(figsize=(6.2,3.2))
for method,col in [('arithmetic',C[0]),('average_conveyance',C[1]),('geometric',C[2])]:
    a=e[(e.case_id=='B02')&(e.method==method)].sort_values('upstream_rs')
    ax.plot(a.upstream_rs,a.residual_m*1000,lw=1.25,color=col,label=method.replace('_',' ').capitalize())
ax.axhline(0,color='#666',lw=.7);ax.set_xlim(275,330)
ax.set_xlabel('Upstream section station (m)');ax.set_ylabel('Reconstructed residual (mm)')
ax.grid(alpha=.2);ax.legend(frameon=False)
save(fig,'Fig04_energy_residual')
