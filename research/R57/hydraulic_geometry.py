import csv
import math
import html
from pathlib import Path
from itertools import product

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parent
G = 9.81

QS = [75.366, 100, 108.694, 131.304, 146.911]
WIDTHS = [15, 20, 25, 30]
ROUGHNESS = [0.025, 0.035, 0.045, 0.055]
SIDE_SLOPES = [0, 1, 2]
BED_SLOPES = [0.001, 0.003, 0.005]
LOSS_COEFFS = [0.1, 0.3, 0.5]

def geometry(y, b, z):
    area = y * (b + z*y)
    perimeter = b + 2*y*math.sqrt(1+z*z)
    top_width = b + 2*z*y
    radius = area/perimeter
    return area, perimeter, top_width, radius

def manning(y, b, z, n, slope):
    a, p, t, r = geometry(y, b, z)
    return a*r**(2/3)*math.sqrt(slope)/n

def froude(q, y, b, z):
    a, p, t, r = geometry(y, b, z)
    return q*math.sqrt(t)/(math.sqrt(G)*a**1.5)

def energy(q, y, b, z):
    a = geometry(y, b, z)[0]
    return y + (q/a)**2/(2*G)

def bisect(fn, lo, hi, tol=1e-10):
    flo, fhi = fn(lo), fn(hi)

    if flo*fhi > 0:
        raise ValueError("Root not bracketed")

    for _ in range(200):
        mid = (lo+hi)/2
        fm = fn(mid)

        if abs(fm) < tol or hi-lo < tol:
            return mid

        if flo*fm <= 0:
            hi = mid
        else:
            lo = mid
            flo = fm

    raise RuntimeError("Root did not converge")

def increasing_root(fn):
    lo, hi = 1e-7, 1.0

    while fn(lo)*fn(hi) > 0:
        hi *= 2
        if hi > 10000:
            raise ValueError("Root search failed")

    return bisect(fn, lo, hi)

def normal_depth(q, b, z, n, slope):
    return increasing_root(
        lambda y: manning(y,b,z,n,slope)-q
    )

def critical_depth(q, b, z):
    return increasing_root(
        lambda y: 1-froude(q,y,b,z)**2
    )

def write_csv(name, rows):
    with open(OUT/name, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

# Independent analytical checks

for q,b in product(QS,WIDTHS):
    expected = (q*q/(G*b*b))**(1/3)
    calculated = critical_depth(q,b,0)
    assert abs(calculated-expected) < 1e-7

normal_rows = []
energy_rows = []

for q,b,n,z,s in product(
    QS, WIDTHS, ROUGHNESS, SIDE_SLOPES, BED_SLOPES
):
    yn = normal_depth(q,b,z,n,s)
    yc = critical_depth(q,b,z)
    a,p,t,r = geometry(yn,b,z)
    velocity = q/a
    fr = froude(q,yn,b,z)

    residual = abs(manning(yn,b,z,n,s)-q)

    assert residual < 1e-5
    assert abs(froude(q,yc,b,z)-1) < 1e-6

    regime = (
        "subcritical" if fr < 0.999
        else "supercritical" if fr > 1.001
        else "near-critical"
    )

    normal_rows.append({
        "discharge_m3s": q,
        "bottom_width_m": b,
        "manning_n": n,
        "side_slope_HV": z,
        "bed_slope": s,
        "normal_depth_m": yn,
        "critical_depth_m": yc,
        "velocity_ms": velocity,
        "froude": fr,
        "flow_regime": regime,
        "specific_energy_m": energy(q,yn,b,z),
        "manning_residual_m3s": residual
    })

    # Hypothetical approach channel.
    # Same bed elevation assumed.
    # Approach bottom width is 1.5 times opening width.
    # Opening normal depth is an imposed trial condition.

    approach_width = 1.5*b

    approach_normal = normal_depth(
        q,approach_width,z,n,s
    )

    approach_critical = critical_depth(
        q,approach_width,z
    )

    opening_energy = energy(q,yn,b,z)

    for k in LOSS_COEFFS:

        def balance(y):
            va = q/geometry(y,approach_width,z)[0]
            vb = velocity

            loss = k*abs(vb*vb-va*va)/(2*G)

            return (
                energy(q,y,approach_width,z)
                - opening_energy
                - loss
            )

        lo = approach_critical
        hi = max(2*lo,yn*2,1)

        upstream_depth = None
        depth_difference = None
        head_loss = None
        energy_residual = None

        status = "conditional_solution"

        if balance(lo) > 1e-8:
            status = "no_bracketed_subcritical_solution"

        else:
            while balance(hi) < 0 and hi < 1000:
                hi *= 2

            if balance(lo)*balance(hi) <= 0:
                upstream_depth = bisect(balance,lo,hi)

                va = q/geometry(
                    upstream_depth,approach_width,z
                )[0]

                head_loss = k*abs(
                    velocity**2-va**2
                )/(2*G)

                depth_difference = (
                    upstream_depth-approach_normal
                )

                energy_residual = abs(
                    balance(upstream_depth)
                )

                assert energy_residual < 1e-6

            else:
                status = "no_bracketed_subcritical_solution"

        energy_rows.append({
            "discharge_m3s": q,
            "opening_bottom_width_m": b,
            "approach_bottom_width_m": approach_width,
            "manning_n": n,
            "side_slope_HV": z,
            "bed_slope": s,
            "loss_coefficient": k,
            "opening_trial_depth_m": yn,
            "opening_froude": fr,
            "approach_normal_depth_m": approach_normal,
            "conditional_upstream_depth_m": upstream_depth,
            "conditional_depth_difference_m": depth_difference,
            "head_loss_m": head_loss,
            "energy_residual_m": energy_residual,
            "status": status
        })

assert len(normal_rows) == 720
assert len(energy_rows) == 2160

write_csv("normal_depth_scenarios.csv",normal_rows)
write_csv("energy_balance_scenarios.csv",energy_rows)

# Publication figures

plt.rcParams.update({
    "font.size": 11,
    "figure.dpi": 150,
    "savefig.dpi": 300
})

def save(fig,name):
    fig.tight_layout()
    for ext in ["png","pdf","svg"]:
        fig.savefig(OUT/f"{name}.{ext}")
    plt.close(fig)

# Figure 1: Roughness sensitivity

fig,ax = plt.subplots(figsize=(9,6))

for b in WIDTHS:
    subset = [
        r for r in normal_rows
        if r["discharge_m3s"] == 108.694
        and r["bottom_width_m"] == b
        and r["side_slope_HV"] == 1
        and r["bed_slope"] == 0.003
    ]

    ax.plot(
        [r["manning_n"] for r in subset],
        [r["normal_depth_m"] for r in subset],
        marker="o",label=f"{b} m"
    )

ax.set_xlabel("Manning roughness coefficient")
ax.set_ylabel("Normal depth (m)")
ax.set_title("R57: Roughness and Opening Sensitivity")
ax.grid(alpha=0.25)
ax.legend(title="Bottom width")
save(fig,"R57_01_Roughness")

# Figure 2: Specific energy curves

fig,ax = plt.subplots(figsize=(9,6))

for b in WIDTHS:
    q = 108.694
    z = 1
    yc = critical_depth(q,b,z)

    depths = [
        0.3+i*0.025 for i in range(200)
    ]

    ax.plot(
        [energy(q,y,b,z) for y in depths],
        depths,label=f"{b} m"
    )

    ax.scatter(energy(q,yc,b,z),yc)

ax.set_xlim(0,12)
ax.set_xlabel("Specific energy (m)")
ax.set_ylabel("Flow depth (m)")
ax.set_title("R57: Specific Energy and Critical Depth")
ax.grid(alpha=0.25)
ax.legend()
save(fig,"R57_02_Specific_Energy")

# Figure 3: Conditional upstream depth differences

fig,ax = plt.subplots(figsize=(9,6))

for b in WIDTHS:
    subset = [
        r for r in energy_rows
        if r["opening_bottom_width_m"] == b
        and r["manning_n"] == 0.035
        and r["side_slope_HV"] == 1
        and r["bed_slope"] == 0.003
        and r["loss_coefficient"] == 0.3
        and r["status"] == "conditional_solution"
    ]

    if subset:
        ax.plot(
            [r["discharge_m3s"] for r in subset],
            [r["conditional_depth_difference_m"]
             for r in subset],
            marker="s",label=f"{b} m"
        )

ax.axhline(0,linewidth=0.8,color="black")
ax.set_xlabel("Discharge (m3/s)")
ax.set_ylabel("Conditional depth difference (m)")
ax.set_title("R57: Hypothetical Contraction Response")
ax.grid(alpha=0.25)
if ax.get_legend_handles_labels()[0]:
    ax.legend()
save(fig,"R57_03_Contraction")

# Figure 4: Flow regime sensitivity

fig,ax = plt.subplots(figsize=(9,6))

for s in BED_SLOPES:
    subset = [
        r for r in normal_rows
        if r["bottom_width_m"] == 20
        and r["manning_n"] == 0.035
        and r["side_slope_HV"] == 1
        and r["bed_slope"] == s
    ]

    ax.plot(
        [r["discharge_m3s"] for r in subset],
        [r["froude"] for r in subset],
        marker="o",label=f"Slope {s}"
    )

ax.axhline(1,linestyle="--",label="Critical flow")
ax.set_xlabel("Discharge (m3/s)")
ax.set_ylabel("Froude number")
ax.set_title("R57: Flow Regime Sensitivity")
ax.grid(alpha=0.25)
ax.legend()
save(fig,"R57_04_Flow_Regime")

# HEC-RAS field data requirements

requirements = [
    ("Cross sections","Surveyed station-elevation coordinates"),
    ("River stations","Verified chainage and flow direction"),
    ("Vertical datum","Benchmark and mean sea level reconciliation"),
    ("Bank stations","Surveyed channel and floodplain limits"),
    ("Reach lengths","Left, channel and right flow path lengths"),
    ("Bridge deck","Verified low chord and deck elevations"),
    ("Abutments","Actual geometry and alignment"),
    ("Roughness","Field-based channel and floodplain estimates"),
    ("Boundary conditions","Observed stage or defensible rating data"),
    ("Calibration","Observed water levels and flood evidence"),
    ("Scour","Bed material and geotechnical investigation")
]

with open(
    OUT/"hecras_data_requirements.csv",
    "w",newline="",encoding="utf-8"
) as f:
    writer = csv.writer(f)
    writer.writerow(["parameter","required_evidence","status"])
    for name,evidence in requirements:
        writer.writerow([name,evidence,"verification_required"])

solved = sum(
    r["status"] == "conditional_solution"
    for r in energy_rows
)

regimes = {
    name: sum(r["flow_regime"] == name for r in normal_rows)
    for name in ["subcritical","supercritical","near-critical"]
}

baseline = [
    r for r in normal_rows
    if r["discharge_m3s"] == 108.694
    and r["manning_n"] == 0.035
    and r["side_slope_HV"] == 1
    and r["bed_slope"] == 0.003
]

lines = [
    "# R57 - Hydraulic Geometry and Energy Balance",
    "",
    "## Computational results",
    "",
    f"- Normal-depth scenarios: {len(normal_rows)}",
    f"- Conditional energy-balance scenarios: {len(energy_rows)}",
    f"- Bracketed conditional solutions: {solved}",
    f"- Unresolved conditional cases: {len(energy_rows)-solved}",
    f"- Flow regime counts: {regimes}",
    "- Numerical residual checks: PASS",
    "- Rectangular critical-depth benchmark checks: PASS",
    "",
    "## Reference sensitivity case",
    "",
    "Q = 108.694 m3/s; n = 0.035; slope = 0.003;",
    "side slope = 1H:1V. All geometry is hypothetical.",
    "",
    "| Width (m) | Normal depth (m) | Critical depth (m) | Velocity (m/s) | Froude |",
    "|---:|---:|---:|---:|---:|"
]

for r in baseline:
    lines.append(
        f"| {r['bottom_width_m']} "
        f"| {r['normal_depth_m']:.3f} "
        f"| {r['critical_depth_m']:.3f} "
        f"| {r['velocity_ms']:.3f} "
        f"| {r['froude']:.3f} |"
    )

lines.extend([
    "",
    "## Methodology",
    "",
    "Manning uniform-flow equation, trapezoidal channel",
    "geometry, critical-flow condition and numerical bisection.",
    "Velocity head coefficient is assumed equal to one.",
    "Approach bottom width is assumed to be 1.5 times opening width.",
    "The opening normal depth is imposed as a trial condition.",
    "Bed elevations are assumed equal in the local energy balance.",
    "",
    "## Limitations",
    "",
    "The model is not a calibrated HEC-RAS simulation.",
    "Conditional depth differences are not verified bridge afflux.",
    "The reference case is not an adopted design flood.",
    "Trapezoidal bottom width is not necessarily equivalent",
    "to the actual clear bridge opening.",
    "No pressure flow, overtopping, hydraulic jump, reach",
    "friction, floodplain routing or debris drag is modelled.",
    "The calculation does not establish safe freeboard.",
    "No surveyed elevations were invented or modified.",
    "",
    "## Data and reproducibility",
    "",
    "- [Normal-depth dataset](normal_depth_scenarios.csv)",
    "- [Energy-balance dataset](energy_balance_scenarios.csv)",
    "- [HEC-RAS requirements](hecras_data_requirements.csv)",
    "- [Python source](hydraulic_geometry.py)",
    "- [Web report](index.html)",
    "",
    "Run: `python hydraulic_geometry.py`",
    "",
    "## Figures",
    ""
])

figures = [
    "R57_01_Roughness",
    "R57_02_Specific_Energy",
    "R57_03_Contraction",
    "R57_04_Flow_Regime"
]

for name in figures:
    lines.extend([f"![{name}]({name}.png)",""])

(OUT/"README.md").write_text(
    "\n".join(lines),encoding="utf-8"
)

# Standalone website report

table_rows = "".join(
    "<tr>"
    f"<td>{r['bottom_width_m']}</td>"
    f"<td>{r['normal_depth_m']:.3f}</td>"
    f"<td>{r['critical_depth_m']:.3f}</td>"
    f"<td>{r['velocity_ms']:.3f}</td>"
    f"<td>{r['froude']:.3f}</td>"
    "</tr>" for r in baseline
)

images = "".join(
    f'<figure><img src="{name}.png" alt="{name}">'
    f'<figcaption>{name.replace("_"," ")} | '
    f'<a href="{name}.pdf">PDF</a> | '
    f'<a href="{name}.svg">SVG</a></figcaption></figure>'
    for name in figures
)

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Maraval WTP Bridge | R57</title>
<style>
body{{font:16px system-ui,sans-serif;background:#f4f7fa;
color:#172b3d;margin:0;line-height:1.65}}
main{{max-width:1100px;margin:auto;padding:32px}}
header{{background:#12334c;color:white;padding:35px;
border-radius:12px}}
section{{background:white;padding:24px;margin:20px 0;
border-radius:10px}}
.metrics{{display:flex;gap:20px;flex-wrap:wrap}}
.metric{{flex:1;min-width:150px;padding:20px;background:#edf3f7}}
.metric strong{{display:block;font-size:32px}}
table{{border-collapse:collapse;width:100%}}
td,th{{padding:12px;border-bottom:1px solid #ddd;text-align:right}}
img{{max-width:100%;height:auto}}
figure{{margin:24px 0}}
a{{color:#17618b}}
.warning{{border-left:5px solid #b8860b}}
</style>
</head>
<body><main>
<header>
<p>MARAVAL WTP BRIDGE | RESEARCH PROGRAMME</p>
<h1>R57 - Hydraulic Geometry and Energy Balance</h1>
<p>Numerical open-channel hydraulics and conditional contraction sensitivity.</p>
</header>
<section class="metrics">
<div class="metric"><strong>720</strong>Normal-depth cases</div>
<div class="metric"><strong>2160</strong>Energy-balance cases</div>
<div class="metric"><strong>{solved}</strong>Conditional solutions</div>
</section>
<section>
<h2>Reference sensitivity case</h2>
<p>Q = 108.694 m3/s, n = 0.035, slope = 0.003,
side slope = 1H:1V.</p>
<table>
<tr><th>Width (m)</th><th>Normal depth (m)</th>
<th>Critical depth (m)</th><th>Velocity (m/s)</th>
<th>Froude</th></tr>
{table_rows}
</table>
</section>
<section>
<h2>Research figures</h2>
{images}
</section>
<section>
<h2>Open research data</h2>
<p><a href="normal_depth_scenarios.csv">Normal-depth CSV</a></p>
<p><a href="energy_balance_scenarios.csv">Energy-balance CSV</a></p>
<p><a href="hecras_data_requirements.csv">HEC-RAS data requirements</a></p>
<p><a href="hydraulic_geometry.py">Python source code</a></p>
</section>
<section class="warning">
<h2>Engineering limitations</h2>
<p>All geometries are hypothetical. Results do not establish
actual flood elevations, bridge afflux, safe freeboard,
structural adequacy or approved design capacity.</p>
<p>Surveyed geometry and hydraulic validation are required.</p>
</section>
</main></body></html>"""

(OUT/"index.html").write_text(page,encoding="utf-8")

print("R57 COMPUTATION COMPLETE")
print("Normal-depth scenarios:",len(normal_rows))
print("Energy-balance scenarios:",len(energy_rows))
print("Conditional solutions:",solved)
print("Unresolved cases:",len(energy_rows)-solved)
print("Flow regimes:",regimes)
print("Numerical consistency: PASS")
