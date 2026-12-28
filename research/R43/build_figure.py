"""Visualise R43 bottom-fibre service sensitivity from the summary table."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

root=Path(__file__).resolve().parent
with (root/"stress_summary.csv").open() as f:
    rows=list(csv.DictReader(f))
plt.rcParams.update({"font.size":10,"svg.hashsalt":"maraval-r43"})
fig,ax=plt.subplots(figsize=(9,4.7),layout="constrained")
for span,color in ((15,"#087e83"),(20,"#365a85"),(25,"#b95b32")):
    r=sorted((r for r in rows if float(r["span_m"])==span and
              float(r["assumed_live_share"])==.45 and r["fiber"]=="girder_bottom"),
             key=lambda r:float(r["assumed_loss_fraction"]))
    ax.plot([100*float(v["assumed_loss_fraction"]) for v in r],
            [float(v["service_III_MPa_min"]) for v in r],marker="o",color=color,label=f"{span} m trial")
limit=float(r[0]["historical_service_III_tension_limit_MPa"])
ax.axhline(limit,color="#943b48",ls="--",label=f"Historical example limit {limit:.2f} MPa")
ax.axhline(0,color="#697586",lw=.8)
ax.set(xlabel="Assumed total prestress loss (%)",ylabel="Minimum Service III stress (MPa)",
       title="Bottom girder fibre · 45% assumed live share")
ax.grid(alpha=.22);ax.legend(fontsize=9)
fig.savefig(root/"service_loss_sensitivity.svg",metadata={"Date":None})
