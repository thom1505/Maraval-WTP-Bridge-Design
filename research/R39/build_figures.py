"""Plot only the inherited trial model and hypothetical grade constraints."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from integrated_screen import HERE, read_structure, grade_interval

plt.rcParams.update({"font.size": 10, "svg.hashsalt": "maraval-r39", "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white"})
fig, (a, b) = plt.subplots(1, 2, figsize=(12, 4.8), layout="constrained")
data = read_structure()
for share, color in zip((.35, .45, .55), ("#087e83", "#365a85", "#bd6239")):
    points = sorted((s, mu / r) for s, sh, mu, r in data if abs(sh-share) < 1e-8)
    a.plot([p[0] for p in points], [p[1] for p in points], marker="o", color=color,
           label=f"{share:.0%} assumed live share")
a.axhline(1, color="#8e3843", linestyle="--", label="Model ratio = 1")
a.set(title="Trial midspan flexure screen", xlabel="Trial bearing spacing (m)",
      ylabel="Trial Mu / model φMn", xticks=[15, 20, 25], ylim=(0, 1.35))
a.grid(alpha=.22)
a.legend(fontsize=8, loc="upper left")
runs = list(range(10, 46))
bounds = [grade_interval(18, 1, 1.4, 17.532, 17.663, r, r, 8) for r in runs]
b.plot(runs, [v[1] for v in bounds], color="#087e83", label="Required lower top level")
b.plot(runs, [v[2] for v in bounds], color="#365a85", label="Maximum top from ties")
b.fill_between(runs, [v[1] for v in bounds], [v[2] for v in bounds],
               where=[v[3] for v in bounds], color="#087e83", alpha=.18)
b.set(title="Hypothetical clearance and grade", xlabel="Straight run each side (m)",
      ylabel="Top elevation (m, assumed common datum)")
b.grid(alpha=.22)
b.legend(fontsize=8, loc="upper left")
fig.suptitle("Maraval R39 · conditional screens only", fontsize=15, fontweight="bold")
fig.savefig(HERE / "conditional_screens.svg", metadata={"Date": None})
