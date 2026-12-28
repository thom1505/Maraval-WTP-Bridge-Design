"""Plot the R42 sampled moment and conditional shear results."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

root=Path(__file__).resolve().parent
with (root/"moment_envelope.csv").open() as f:
    moments=list(csv.DictReader(f))
with (root/"shear_sensitivity.csv").open() as f:
    shear=list(csv.DictReader(f))
plt.rcParams.update({"font.size":10,"svg.hashsalt":"maraval-r42"})
fig,(a,b)=plt.subplots(1,2,figsize=(12,4.8),layout="constrained")
for share,color in ((.35,"#087e83"),(.45,"#365a85"),(.55,"#b95b32")):
    rows=sorted((r for r in moments if float(r["assumed_live_share"])==share),
                key=lambda r:float(r["span_m"]))
    a.plot([float(r["span_m"]) for r in rows],[float(r["sampled_peak_ratio"]) for r in rows],
           marker="o",label=f"{share:.0%} live share",color=color)
a.axhline(1,color="#943b48",ls="--",label="Model ratio 1")
a.set(xlabel="Trial span (m)",ylabel="Sampled Mu / trial φMn",title="Flexure along span",xticks=[15,20,25])
a.legend(fontsize=8);a.grid(alpha=.2)
for theta,color in ((30,"#087e83"),(35,"#365a85"),(40,"#b95b32"),(45,"#943b48")):
    rows=sorted((r for r in shear if float(r["span_m"])==15 and
        float(r["assumed_live_share"])==.45 and float(r["assumed_theta_deg"])==theta),
        key=lambda r:float(r["trial_spacing_mm"]))
    b.plot([float(r["trial_spacing_mm"]) for r in rows],[float(r["demand_ratio"]) for r in rows],
           marker="o",label=f"θ = {theta}°",color=color)
b.axhline(1,color="#555555",ls="--",label="Model ratio 1")
b.set(xlabel="Assumed stirrup spacing (mm)",ylabel="Support proxy / shear screen",
      title="Conditional shear sensitivity")
b.legend(fontsize=8);b.grid(alpha=.2)
fig.suptitle("R42 · trial calculations only",fontsize=15,fontweight="bold")
fig.savefig(root/"structural_screens.svg",metadata={"Date":None})
