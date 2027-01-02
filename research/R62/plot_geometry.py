"""Plot seed means and seed ranges for the geometry experiment."""
import os
os.environ['MPLBACKEND']='Agg'
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parent
s=pd.read_csv(R/'results/summary.csv')
plt.rcParams.update({'font.family':'serif','font.size':8,'axes.spines.top':False,'axes.spines.right':False})
fig,ax=plt.subplots(figsize=(3.35,2.65),layout='constrained')
styles=[('rectangular_assumption','Rectangular assumption','#333333','--','x'),
 ('et_blind','ET without z','#a16a2e',':','s'),('et_geometry','ET with z','#a16a2e','-','o'),
 ('rf_blind','RF without z','#286c83',':','s'),('rf_geometry','RF with z','#286c83','-','o')]
for m,label,c,ls,marker in styles:
 g=s[s.model==m].groupby('z').mae.agg(['mean','min','max']).reindex([.75,2.,3.])
 ax.errorbar([.75,2.,3.],g['mean'],yerr=np.maximum(0,np.array([g['mean']-g['min'],g['max']-g['mean']])),label=label,color=c,linestyle=ls,marker=marker,markersize=3,capsize=2,linewidth=1.1)
ax.set_xticks([.75,2.,3.],['0.75','2','3'])
ax.set_xlabel('Opening side slope z (H/V)')
ax.set_ylabel('Threshold MAE (m)')
ax.set_ylim(0,8.8);ax.grid(axis='y',alpha=.22);ax.set_axisbelow(True)
ax.legend(loc='upper left',frameon=False,fontsize=6.5,ncol=2,columnspacing=.7,handlelength=2)
for ext in ('pdf','png','svg'):fig.savefig(R/'figures'/('Fig07_geometry.'+ext),dpi=400)
plt.close(fig)
