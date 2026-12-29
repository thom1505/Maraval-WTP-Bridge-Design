"""Illustrative sensitivity plot. Requires matplotlib."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scour_screen import evaluate,critical_velocity

HERE=Path(__file__).resolve().parent
fig,axes=plt.subplots(1,2,figsize=(11,4.6),layout="constrained")
qs=[25+i*.5 for i in range(151)]
axes[0].plot(qs,[q/40 for q in qs],color="#17304b",lw=2.4,label="Approach velocity")
for d,color in [(.0005,"#a6522d"),(.005,"#007e83"),(.05,"#6b4c9a")]:
    label=f"D50 = {d*1000:g} mm"
    axes[0].axhline(critical_velocity(2,d),color=color,ls="--",label=label)
    values=[evaluate(q,12.5,2,d)["positive_contraction_scour_m"] for q in qs]
    axes[1].plot(qs,[float("nan") if v is None else v for v in values],
                 color=color,lw=2,label=label)
axes[0].set(title="Approach velocity and motion thresholds",ylabel="Velocity (m/s)")
axes[1].set(title="Clear-water candidate only",ylabel="Positive contraction estimate (m)")
for ax in axes:
    ax.set_xlabel("Hypothetical discharge (m³/s)")
    ax.grid(alpha=.22)
    ax.legend(fontsize=8)
fig.suptitle("Illustrative only · no Maraval design flood or bed material established",fontsize=12)
fig.savefig(HERE/"hypothetical_scour.svg",metadata={"Date":None})
