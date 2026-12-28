"""Render R33 research figures and review PDF. Requires matplotlib."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle
from hydraulic_screen import scenario_peaks,rectangle

HERE=Path(__file__).resolve().parent
NAVY='#17304b'; TEAL='#007e83'; RUST='#b75e28'; RED='#a64436'
COLORS=(TEAL,'#4e70ad',RUST)

def header(fig,title,subtitle):
    fig.text(.07,.94,'MARAVAL WTP  /  R33',color=TEAL,weight='bold',fontsize=11)
    fig.text(.07,.89,title,color=NAVY,weight='bold',fontsize=20)
    fig.text(.07,.85,subtitle,color=NAVY,fontsize=10)
    fig.text(.07,.035,'RESEARCH SCREEN  •  No design flood, water level or opening has been approved.',
             color=RED,fontsize=9)

def envelope():
    fig=plt.figure(figsize=(11,8.5));header(fig,'Hydraulic sensitivity',
        'Trial rectangular opening. Depth 2.5 m, skew 30°, blockage 20% are imposed assumptions.')
    axs=[fig.add_axes([.12,.51,.77,.27]),fig.add_axes([.12,.16,.77,.27])]
    for (name,q),color in zip(scenario_peaks(),COLORS):
        widths=[10,12,15,20]
        rows=[rectangle(q,b,2.5,30,.2) for b in widths]
        for ax,key in zip(axs,('velocity_m_s','min_specific_energy_m')):
            ax.plot(widths,[r[key] for r in rows],marker='o',color=color,lw=1.7,
                    label=f'R05 {q:.1f} m³/s')
    axs[0].set(title='Continuity velocity at imposed depth',ylabel='Velocity (m/s)')
    axs[1].set(title='Lossless minimum specific energy',ylabel='Energy above bed (m)')
    for ax in axs:
        ax.set_xlabel('Trial clear width along crossing (m)')
        ax.grid(alpha=.2);ax.legend(fontsize=8,loc='upper right')
    fig.text(.12,.095,'R05 flows are hypothetical storm outputs, without return periods. Energy is not a flood level.',
             color=NAVY,fontsize=9)
    return fig

def clearance():
    fig=plt.figure(figsize=(11,8.5));header(fig,'Freeboard decision worksheet',
        'Symbolic section only. Vertical distances and levels are not surveyed.')
    ax=fig.add_axes([.11,.19,.78,.60]);ax.set(xlim=(0,10),ylim=(0,7));ax.set_axis_off()
    ax.add_patch(Rectangle((1,4.4),5,.55,facecolor='#c6dbe0',edgecolor=NAVY,lw=1.5))
    ax.plot([.7,7.3],[2,2],color='#4e70ad',lw=2)
    ax.text(.8,1.7,'Design water surface  Zwater',color='#4e70ad',fontsize=12)
    ax.text(1,5.15,'Structural deck top  Ztop',color=NAVY,fontsize=12)
    ax.text(1,4.12,'Lowest soffit  Zsoffit',color=NAVY,fontsize=12)
    ax.annotate('',xy=(7,4.4),xytext=(7,2),arrowprops=dict(arrowstyle='<->',color=TEAL,lw=1.6))
    ax.text(7.2,3.2,'Available\nfreeboard',color=TEAL,va='center',fontsize=12)
    ax.annotate('',xy=(6.4,4.95),xytext=(6.4,4.4),arrowprops=dict(arrowstyle='<->',color=RUST,lw=1.6))
    ax.text(6.7,5.2,'Structural depth',color=RUST,fontsize=11)
    ax.text(.8,.65,'Margin = Ztop − structural depth − Zwater − required freeboard',
            color=NAVY,fontsize=12,weight='bold')
    fig.text(.11,.10,'R32 trial depth is 1.40 m. Confirm the lowest obstruction and use one verified vertical datum.',
             color=NAVY,fontsize=10)
    return fig

def gates():
    fig=plt.figure(figsize=(11,8.5));header(fig,'Design decision register',
        'Information required before selecting a bridge opening or fixing deck elevation.')
    ax=fig.add_axes([.07,.22,.86,.58]);ax.set_axis_off()
    data=[['Decision','Evidence needed','Status'],
      ['Survey reference','Datum, benchmarks, point coordinates','Layout2 supplied'],
      ['Design flood','Approved event and hydrology','Open'],
      ['Water level','Surveyed sections, roughness, boundaries','Open'],
      ['Clearance','Lowest soffit and required freeboard','Open'],
      ['Scour','Bed material, velocities, channel stability','Open'],
      ['Foundations','Geotechnical investigation and scour level','Open'],
      ['Structural span','Bearings, loads, utilities and design criteria','Trial only']]
    t=ax.table(cellText=data[1:],colLabels=data[0],loc='center',cellLoc='left',
               colWidths=[.24,.52,.24]);t.auto_set_font_size(False);t.set_fontsize(10);t.scale(1,2.4)
    for (r,c),cell in t.get_celld().items():
        cell.set_edgecolor('white');cell.set_facecolor(NAVY if r==0 else ('#e9f2f3' if r%2 else '#f4f7f8'))
        if r==0:cell.set_text_props(color='white',weight='bold')
    fig.text(.07,.14,'Use the surveying team’s records to establish the hydraulic model geometry.',
             color=NAVY,fontsize=10)
    fig.text(.07,.10,'The register is a proposed work plan. Approval responsibilities remain to be confirmed.',
             color=NAVY,fontsize=10)
    return fig

def main():
    pages=[('hydraulic_envelope.svg',envelope()),('freeboard_worksheet.svg',clearance()),
           ('decision_register.svg',gates())]
    with PdfPages(HERE/'Maraval_R33_Hydraulic_Review.pdf') as pdf:
        for name,fig in pages:
            fig.savefig(HERE/name,facecolor='white')
            pdf.savefig(fig,facecolor='white')
            plt.close(fig)
if __name__=='__main__':main()
