"""Visualise fictional single-channel sensitivity. No site flood elevations."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from synthetic_cases import cases
from normal_depth import HERE

rows = cases()
names = list(dict.fromkeys(r["scenario"] for r in rows))
plt.rcParams.update({"font.size": 10, "svg.hashsalt": "maraval-r40"})
fig, axes = plt.subplots(1, 3, figsize=(13, 4.5), layout="constrained", sharey=True)
for ax, name in zip(axes, names):
    selected = [r for r in rows if r["scenario"] == name]
    for n, color in zip((.03,.045,.06), ("#087e83","#365a85","#bd6239")):
        series = sorted((r for r in selected if r["synthetic_n"] == n),
                        key=lambda r:r["synthetic_energy_slope"])
        ax.plot([r["synthetic_energy_slope"] for r in series],
                [r["depth_m"] if r["depth_m"] is not None else float("nan") for r in series],
                marker="o", color=color, label=f"n = {n}")
    q = selected[0]["hypothetical_q_m3_s"]
    ax.set_title(f"R05 hypothetical Q = {q:.1f} m³/s")
    ax.set_xlabel("Assumed energy slope (m/m)")
    ax.set_ylim(0, 8.5)
    ax.grid(alpha=.25)
axes[0].set_ylabel("Depth in fictional channel (m)")
axes[0].legend(fontsize=8)
fig.suptitle("R40 · fictional channel sensitivity — no Maraval water levels", fontweight="bold")
fig.savefig(HERE / "fictional_depth_sensitivity.svg", metadata={"Date":None})
