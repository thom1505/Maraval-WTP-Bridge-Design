import csv
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parent

G = 9.81
DISCHARGES = [75.366, 100, 108.694, 131.304, 146.911]
WIDTHS = [15, 20, 25, 30]
BLOCKAGES = [0, 0.10, 0.25, 0.40]

rows = []

for q in DISCHARGES:
    for width in WIDTHS:
        for blockage in BLOCKAGES:

            effective_width = width * (1 - blockage)
            yc = (q**2 / (G * effective_width**2))**(1/3)
            energy = 1.5 * yc
            velocity = q / (effective_width * yc)
            froude = velocity / math.sqrt(G * yc)

            assert abs(froude - 1) < 1e-10

            rows.append({
                "discharge_m3s": q,
                "opening_m": width,
                "width_loss_pct": blockage * 100,
                "effective_width_m": effective_width,
                "critical_depth_m": yc,
                "minimum_specific_energy_m": energy,
                "critical_velocity_ms": velocity,
                "froude_number": froude
            })

assert len(rows) == 80

with open(
    OUT / "critical_energy_sensitivity.csv",
    "w", newline=""
) as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

plt.rcParams.update({
    "font.size": 11,
    "axes.labelsize": 12,
    "figure.dpi": 150,
    "savefig.dpi": 300
})

# Figure 1: Opening width sensitivity

fig, ax = plt.subplots(figsize=(9, 6))

for blockage in BLOCKAGES:
    subset = [
        r for r in rows
        if r["discharge_m3s"] == 108.694
        and r["width_loss_pct"] == blockage * 100
    ]

    ax.plot(
        [r["opening_m"] for r in subset],
        [r["critical_depth_m"] for r in subset],
        marker="o",
        label=f"{blockage*100:.0f}% width loss"
    )

ax.set_xlabel("Nominal bridge opening (m)")
ax.set_ylabel("Critical depth (m)")
ax.set_title("Maraval R56: Bridge Opening Sensitivity")
ax.grid(alpha=0.25)
ax.legend()
fig.tight_layout()

for ext in ["png", "pdf", "svg"]:
    fig.savefig(OUT / f"R56_01_Opening_Sensitivity.{ext}")

plt.close(fig)

# Figure 2: Minimum specific energy

fig, ax = plt.subplots(figsize=(9, 6))

for width in WIDTHS:
    subset = [
        r for r in rows
        if r["opening_m"] == width
        and r["width_loss_pct"] == 25
    ]

    ax.plot(
        [r["discharge_m3s"] for r in subset],
        [r["minimum_specific_energy_m"] for r in subset],
        marker="s",
        label=f"{width} m opening"
    )

ax.set_xlabel("Discharge (m3/s)")
ax.set_ylabel("Minimum specific energy (m)")
ax.set_title("Energy Threshold at 25% Effective Width Loss")
ax.grid(alpha=0.25)
ax.legend()
fig.tight_layout()

for ext in ["png", "pdf", "svg"]:
    fig.savefig(OUT / f"R56_02_Energy_Threshold.{ext}")

plt.close(fig)

# Figure 3: Velocity sensitivity

fig, ax = plt.subplots(figsize=(9, 6))

for width in WIDTHS:
    subset = [
        r for r in rows
        if r["opening_m"] == width
        and r["discharge_m3s"] == 108.694
    ]

    ax.plot(
        [r["width_loss_pct"] for r in subset],
        [r["critical_velocity_ms"] for r in subset],
        marker="o",
        label=f"{width} m opening"
    )

ax.set_xlabel("Assumed effective width loss (%)")
ax.set_ylabel("Critical velocity (m/s)")
ax.set_title("Maraval R56: Velocity Sensitivity")
ax.grid(alpha=0.25)
ax.legend()
fig.tight_layout()

for ext in ["png", "pdf", "svg"]:
    fig.savefig(OUT / f"R56_03_Velocity_Sensitivity.{ext}")

plt.close(fig)

# Generate research documentation

lines = [
    "# R56 - Bridge Opening and Hydraulic Energy Sensitivity",
    "",
    "## Purpose",
    "",
    "Evaluate the sensitivity of idealised rectangular hydraulic",
    "openings to discharge and assumed effective width loss.",
    "",
    "## Methods",
    "",
    "- Five exploratory discharges.",
    "- Four nominal bridge openings.",
    "- Four effective width loss scenarios.",
    "- 80 deterministic simulations.",
    "- Critical depth: yc = (Q^2 / (g*b^2))^(1/3).",
    "- Minimum specific energy: Emin = 1.5*yc.",
    "- All analytical Froude consistency checks passed.",
    "",
    "## Reference discharge: 108.694 m3/s",
    "",
    "| Opening (m) | Width loss (%) | Critical depth (m) | Energy (m) | Velocity (m/s) |",
    "|---:|---:|---:|---:|---:|"
]

for r in rows:
    if r["discharge_m3s"] == 108.694:
        lines.append(
            f"| {r['opening_m']} "
            f"| {r['width_loss_pct']:.0f} "
            f"| {r['critical_depth_m']:.3f} "
            f"| {r['minimum_specific_energy_m']:.3f} "
            f"| {r['critical_velocity_ms']:.3f} |"
        )

lines.extend([
    "",
    "## Research figures",
    "",
    "![Opening sensitivity](R56_01_Opening_Sensitivity.png)",
    "",
    "![Energy threshold](R56_02_Energy_Threshold.png)",
    "",
    "![Velocity sensitivity](R56_03_Velocity_Sensitivity.png)",
    "",
    "## Reproducibility",
    "",
    "Run `python hydraulic_sensitivity.py`.",
    "",
    "[Complete simulation dataset](critical_energy_sensitivity.csv)",
    "",
    "## Limitations",
    "",
    "This is an analytical sensitivity experiment, not a calibrated",
    "HEC-RAS bridge model. Width loss is an idealised obstruction",
    "proxy and does not represent debris geometry or drag losses.",
    "Critical depth is not a predicted flood elevation.",
    "The Froude check verifies internal analytical consistency only.",
    "Discharges are exploratory, not approved design floods.",
    "Survey geometry, afflux, tailwater, freeboard, scour and",
    "structural adequacy remain unverified.",
    "",
    "## Journal research contribution",
    "",
    "The dataset establishes analytical benchmarks for subsequent",
    "hydraulic model comparison and grouped machine-learning validation.",
    "Machine learning should be assessed against analytical baselines",
    "and must not be presented as independent physical validation.",
])

(OUT / "README.md").write_text(
    "\n".join(lines) + "\n", encoding="utf-8"
)

print("R56 COMPLETE")
print(f"Scenarios: {len(rows)}")
print("Analytical consistency: PASS")
print(f"Results directory: {OUT}")
