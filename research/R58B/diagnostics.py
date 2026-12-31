import ast
import csv
import math
import sys
import html
from pathlib import Path
from collections import Counter

import numpy as np
from scipy.optimize import brentq, minimize_scalar

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
SOURCE = ROOT / "research/R58A/verification.py"

# -------------------------------------------------
# 1. Load existing hydraulic functions without
# rerunning the entire R58A research programme.
# -------------------------------------------------

source_text = SOURCE.read_text(encoding="utf-8-sig")
tree = ast.parse(source_text)

prefix = []

for node in tree.body:

    if isinstance(node, ast.For):
        break

    prefix.append(node)

namespace = {
    "__file__": str(SOURCE),
    "__name__": "r58a_hydraulic_functions"
}

module = ast.Module(
    body=prefix,
    type_ignores=[]
)

exec(
    compile(module,str(SOURCE),"exec"),
    namespace
)

required = [
    "solve",
    "compare",
    "normal_depth",
    "critical_depth",
    "froude",
    "energy",
    "velocity",
    "friction_slope",
    "bed"
]

for name in required:

    if name not in namespace:

        raise RuntimeError(
            f"Required R58A function missing: {name}"
        )

solve = namespace["solve"]
compare = namespace["compare"]
critical = namespace["critical_depth"]
normal = namespace["normal_depth"]
froude = namespace["froude"]
energy = namespace["energy"]
velocity = namespace["velocity"]
bed = namespace["bed"]

G = 9.81

# -------------------------------------------------
# 2. Read original R58A experiment
# -------------------------------------------------

input_file = (
    ROOT / "research/R58A/combined_uncertainty.csv"
)

with open(
    input_file,encoding="utf-8-sig"
) as f:

    original = list(csv.DictReader(f))

assert len(original)==144

parameter_names = [
    "q","opening","blockage","n",
    "dx","boundary","kc","ke"
]

def parameters(row):

    return {
        k:float(row[k])
        for k in parameter_names
    }

# -------------------------------------------------
# 3. Capture the first unresolved section
# -------------------------------------------------

def traced_solve(params):

    captured = {}

    def tracer(frame,event,arg):

        if frame.f_code is solve.__code__:

            if event=="return":

                captured.update(frame.f_locals)

            return tracer

        return None

    previous = sys.gettrace()

    try:

        sys.settrace(tracer)

        profile,status = solve(**params)

    finally:

        sys.settrace(previous)

    return profile,status,captured

# -------------------------------------------------
# 4. Enhanced root-search diagnostic
# -------------------------------------------------

def investigate_balance(balance,yc,yd):

    lower = yc*(1+1e-9)
    upper = max(100.0,yd*20,yc*20)

    grid = np.geomspace(
        lower,upper,4096
    )

    values = np.array([
        balance(float(y))
        for y in grid
    ])

    roots = []

    for i in range(len(grid)-1):

        a = float(grid[i])
        b = float(grid[i+1])

        fa = values[i]
        fb = values[i+1]

        if fa==0:

            roots.append(a)

        if fa*fb<0:

            roots.append(
                brentq(
                    balance,a,b,
                    xtol=1e-11
                )
            )

    # Refine sampled local minima and maxima.
    # This helps identify narrow root brackets.

    extrema = []

    for i in range(1,len(grid)-1):

        is_min = (
            values[i]<=values[i-1]
            and values[i]<=values[i+1]
        )

        is_max = (
            values[i]>=values[i-1]
            and values[i]>=values[i+1]
        )

        if not (is_min or is_max):
            continue

        sign = 1 if is_min else -1

        result = minimize_scalar(
            lambda y: sign*balance(y),
            bounds=(
                float(grid[i-1]),
                float(grid[i+1])
            ),
            method="bounded",
            options={"xatol":1e-12}
        )

        if not result.success:
            continue

        y = float(result.x)
        fy = balance(y)

        extrema.append((y,fy))

        for endpoint in [
            float(grid[i-1]),
            float(grid[i+1])
        ]:

            if fy*balance(endpoint)<0:

                a,b = sorted([y,endpoint])

                roots.append(
                    brentq(
                        balance,a,b,
                        xtol=1e-11
                    )
                )

    roots = sorted({
        round(y,10)
        for y in roots
        if y>yc
        and abs(balance(y))<1e-6
    })

    minimum = min(
        list(values)+[
            v for _,v in extrema
        ]
    )

    maximum = max(
        list(values)+[
            v for _,v in extrema
        ]
    )

    return {
        "roots":roots,
        "minimum_residual":float(minimum),
        "maximum_residual":float(maximum),
        "critical_residual":balance(lower),
        "search_upper_depth_m":upper,
        "depth_grid":grid,
        "residual_grid":values
    }

# -------------------------------------------------
# 5. Diagnose each original experiment
# -------------------------------------------------

diagnostics = []
curves = []
ml_rows = []

for i,row in enumerate(original,1):

    p = parameters(row)

    profile,status,local = traced_solve(p)

    base_params = dict(p)
    base_params["opening"] = None
    base_params["blockage"] = 0

    baseline,base_status,_ = traced_solve(
        base_params
    )

    effective_width = (
        p["opening"]*(1-p["blockage"])
    )

    yc_opening = critical(
        p["q"],effective_width
    )

    downstream_depth = normal(
        p["q"],30,p["n"]
    )*p["boundary"]

    downstream_fr = froude(
        p["q"],downstream_depth,30
    )

    result = {
        "scenario_id":i,
        **p,
        "effective_width_m":effective_width,
        "unit_discharge_m2s":
            p["q"]/effective_width,
        "opening_critical_depth_m":
            yc_opening,
        "opening_minimum_specific_energy_m":
            1.5*yc_opening,
        "downstream_depth_m":
            downstream_depth,
        "downstream_froude":
            downstream_fr,
        "original_status":row["status"],
        "original_baseline_status":
            row["baseline_status"],
        "reproduced_status":status,
        "reproduced_baseline_status":
            base_status,
        "diagnosis":"",
        "failure_station_m":None,
        "failure_width_m":None,
        "local_critical_depth_m":None,
        "downstream_energy_grade_m":None,
        "residual_at_critical_m":None,
        "minimum_sampled_residual_m":None,
        "maximum_sampled_residual_m":None,
        "enhanced_root_count":None,
        "enhanced_root_depth_m":None,
        "enhanced_root_froude":None,
        "enhanced_root_residual_m":None,
        "search_upper_depth_m":None
    }

    # Successful paired comparison

    if status=="solved" and base_status=="solved":

        result["diagnosis"] = "resolved"

    # Downstream boundary incompatibility

    elif status=="unsupported_boundary":

        result["diagnosis"] = (
            "downstream_boundary_not_subcritical"
        )

    # Baseline itself unresolved

    elif status=="solved":

        result["diagnosis"] = (
            "baseline_unresolved"
        )

    # Investigate failed local energy equation

    elif (
        "balance" in local
        and "yc" in local
        and "xu" in local
    ):

        balance = local["balance"]

        test = investigate_balance(
            balance,
            local["yc"],
            local["yd"]
        )

        result.update({
            "failure_station_m":
                local["xu"],
            "failure_width_m":
                local["bu"],
            "local_critical_depth_m":
                local["yc"],
            "downstream_energy_grade_m":
                local["ed"],
            "residual_at_critical_m":
                test["critical_residual"],
            "minimum_sampled_residual_m":
                test["minimum_residual"],
            "maximum_sampled_residual_m":
                test["maximum_residual"],
            "enhanced_root_count":
                len(test["roots"]),
            "search_upper_depth_m":
                test["search_upper_depth_m"]
        })

        if test["roots"]:

            root = max(test["roots"])

            result.update({
                "diagnosis":
                    "additional_local_root_detected",
                "enhanced_root_depth_m":root,
                "enhanced_root_froude":
                    froude(
                        p["q"],root,local["bu"]
                    ),
                "enhanced_root_residual_m":
                    abs(balance(root))
            })

        elif test["minimum_residual"]>0:

            result["diagnosis"] = (
                "no_root_detected_positive_residual"
            )

        elif test["maximum_residual"]<0:

            result["diagnosis"] = (
                "no_root_detected_negative_residual"
            )

        else:

            result["diagnosis"] = (
                "root_search_inconclusive"
            )

        # Retain diagnostic energy curves for
        # representative unresolved cases.

        if len(curves)<12:

            curves.append({
                "scenario_id":i,
                "q":p["q"],
                "blockage":p["blockage"],
                "station":local["xu"],
                "yc":local["yc"],
                "depth":test["depth_grid"],
                "residual":test["residual_grid"],
                "diagnosis":result["diagnosis"]
            })

    else:

        result["diagnosis"] = (
            "unresolved_other"
        )

    diagnostics.append(result)

    # Machine-learning inputs are restricted to
    # pre-simulation hydraulic parameters.
    # Post-solution diagnostics are excluded.

    solved = int(
        status=="solved"
        and base_status=="solved"
    )

    ml_rows.append({
        "scenario_id":i,
        "discharge_m3s":p["q"],
        "nominal_opening_m":p["opening"],
        "width_loss_fraction":p["blockage"],
        "effective_width_m":effective_width,
        "manning_n":p["n"],
        "downstream_depth_multiplier":
            p["boundary"],
        "contraction_coefficient":p["kc"],
        "expansion_coefficient":p["ke"],
        "unit_discharge_m2s":
            p["q"]/effective_width,
        "critical_depth_m":yc_opening,
        "minimum_specific_energy_m":
            1.5*yc_opening,
        "solver_resolved":solved,
        "conditional_afflux_m":
            row["afflux_at_280m_m"]
            if solved else ""
    })

    print(
        f"Scenario {i:03d}/144:",
        result["diagnosis"]
    )

# -------------------------------------------------
# 6. Reproducibility verification
# -------------------------------------------------

mismatches = [
    r for r in diagnostics
    if (
        r["original_status"]
        !=r["reproduced_status"]
        or
        r["original_baseline_status"]
        !=r["reproduced_baseline_status"]
    )
]

if mismatches:

    raise RuntimeError(
        f"R58A status reproduction mismatch: "
        f"{len(mismatches)} cases"
    )

counts = Counter(
    r["diagnosis"] for r in diagnostics
)

assert len(diagnostics)==144

resolved = counts["resolved"]
unresolved = len(diagnostics)-resolved

assert resolved==41
assert unresolved==103

print("R58A status reproduction: PASS")

# -------------------------------------------------
# 7. Export research datasets
# -------------------------------------------------

def write_csv(name,rows):

    if not rows:
        return

    with open(
        OUT/name,"w",
        newline="",encoding="utf-8"
    ) as f:

        writer = csv.DictWriter(
            f,fieldnames=list(rows[0])
        )

        writer.writeheader()
        writer.writerows(rows)

write_csv(
    "hydraulic_diagnostics.csv",
    diagnostics
)

write_csv(
    "pycaret_candidate_dataset.csv",
    ml_rows
)

write_csv(
    "diagnostic_summary.csv",
    [
        {
            "diagnosis":k,
            "count":v,
            "percentage":100*v/144
        }
        for k,v in counts.items()
    ]
)

# -------------------------------------------------
# 8. Publication-quality figures
# -------------------------------------------------

plt.rcParams.update({
    "font.size":11,
    "figure.dpi":150,
    "savefig.dpi":300
})

def save(fig,name):

    fig.tight_layout()

    for ext in ["png","pdf","svg"]:

        fig.savefig(OUT/f"{name}.{ext}")

    plt.close(fig)

# Diagnostic classification

fig,ax = plt.subplots(figsize=(11,6))

labels = [
    k.replace("_"," ")
    for k in counts
]

ax.barh(labels,list(counts.values()))

ax.set_xlabel("Number of scenarios")
ax.set_title("R58B: Hydraulic Solver Diagnostics")
ax.grid(axis="x",alpha=0.25)

save(fig,"R58B_01_Diagnostics")

# Critical depth sensitivity

fig,ax = plt.subplots(figsize=(9,6))

for blockage in [0,0.10,0.25,0.40]:

    qs = np.linspace(75,150,100)

    b = 20*(1-blockage)

    ys = [
        critical(q,b)
        for q in qs
    ]

    ax.plot(
        qs,ys,
        label=f"{blockage*100:.0f}% width loss"
    )

ax.set_xlabel("Discharge (m3/s)")
ax.set_ylabel("Critical depth (m)")
ax.set_title("R58B: Critical Depth at Trial Opening")
ax.legend()
ax.grid(alpha=0.25)

save(fig,"R58B_02_Critical_Depth")

# Minimum specific energy

fig,ax = plt.subplots(figsize=(9,6))

for blockage in [0,0.10,0.25,0.40]:

    qs = np.linspace(75,150,100)

    b = 20*(1-blockage)

    es = [
        1.5*critical(q,b)
        for q in qs
    ]

    ax.plot(
        qs,es,
        label=f"{blockage*100:.0f}% width loss"
    )

ax.set_xlabel("Discharge (m3/s)")
ax.set_ylabel("Minimum specific energy (m)")
ax.set_title("R58B: Minimum Energy Requirement")
ax.legend()
ax.grid(alpha=0.25)

save(fig,"R58B_03_Minimum_Energy")

# Solver resolution rate by discharge and blockage

qs = sorted({
    r["q"] for r in diagnostics
})

blocks = sorted({
    r["blockage"] for r in diagnostics
})

matrix = np.zeros(
    (len(blocks),len(qs))
)

for i,b in enumerate(blocks):

    for j,q in enumerate(qs):

        subset = [
            r for r in diagnostics
            if r["q"]==q
            and r["blockage"]==b
        ]

        matrix[i,j] = (
            100*sum(
                r["diagnosis"]=="resolved"
                for r in subset
            )/len(subset)
        )

fig,ax = plt.subplots(figsize=(9,6))

im = ax.imshow(
    matrix,
    vmin=0,vmax=100,
    cmap="viridis",
    aspect="auto"
)

ax.set_xticks(
    range(len(qs)),
    [f"{q:.1f}" for q in qs]
)

ax.set_yticks(
    range(len(blocks)),
    [f"{b*100:.0f}%" for b in blocks]
)

for i in range(len(blocks)):

    for j in range(len(qs)):

        ax.text(
            j,i,f"{matrix[i,j]:.0f}%",
            ha="center",va="center",
            color="white"
            if matrix[i,j]<55 else "black"
        )

ax.set_xlabel("Discharge (m3/s)")
ax.set_ylabel("Effective width loss")
ax.set_title("R58B: Numerical Resolution Rate")

fig.colorbar(
    im,ax=ax,
    label="Resolved scenarios (%)"
)

save(fig,"R58B_04_Resolution_Map")

# Representative failed energy equations

if curves:

    fig,ax = plt.subplots(figsize=(10,6))

    for c in curves[:6]:

        mask = c["depth"]<=c["yc"]*5

        ax.plot(
            c["depth"][mask],
            c["residual"][mask],
            label=f"Case {c['scenario_id']}"
        )

    ax.axhline(
        0,color="black",linestyle="--"
    )

    ax.set_xlabel("Trial upstream depth (m)")
    ax.set_ylabel("Energy equation residual (m)")
    ax.set_title("R58B: Local Energy-Balance Diagnostics")
    ax.legend()
    ax.grid(alpha=0.25)

    save(fig,"R58B_05_Energy_Residuals")

# -------------------------------------------------
# 9. Technical research report
# -------------------------------------------------

lines = [
    "# R58B - Hydraulic Control and Solver Diagnostics",
    "",
    "## Research objective",
    "",
    "Investigate unresolved subcritical hydraulic simulations",
    "using the original R58A energy equation, boundary",
    "conditions and an enhanced numerical root search.",
    "",
    "## Reproducibility",
    "",
    "- Original scenarios: 144",
    "- Original solver status reproduction: PASS",
    f"- Resolved paired scenarios: {resolved}",
    f"- Unresolved paired scenarios: {unresolved}",
    "",
    "## Diagnostic findings",
    "",
    "| Diagnostic category | Cases |",
    "|---|---:|"
]

for k,v in counts.items():

    lines.append(
        f"| {k.replace('_',' ')} | {v} |"
    )

lines.extend([
    "",
    "## Hydraulic interpretation",
    "",
    "For a rectangular channel, critical depth is",
    "calculated from discharge and effective width.",
    "Minimum specific energy equals 1.5 times",
    "critical depth.",
    "",
    "These theoretical quantities describe the local",
    "minimum-energy condition. They do not independently",
    "establish actual bridge choking.",
    "",
    "The enhanced root search examines the failed local",
    "energy equation over a finite subcritical depth range.",
    "Sampled extrema are refined using numerical optimization.",
    "",
    "An additional root is a candidate local solution.",
    "It does not establish a recovered complete profile.",
    "",
    "No detected root is not mathematical proof that",
    "no physical solution exists.",
    "",
    "## Machine-learning preparation",
    "",
    "The candidate dataset contains pre-simulation",
    "hydraulic parameters and solver-resolution labels.",
    "",
    "The classification target is numerical resolution,",
    "not bridge safety or confirmed hydraulic choking.",
    "",
    "Conditional afflux is retained only for resolved cases.",
    "Post-solution diagnostic variables are excluded from",
    "the candidate machine-learning feature set.",
    "",
    "Scenario ID must not be used as a predictor.",
    "The regression target must not be used as a",
    "classification predictor, or vice versa.",
    "",
    "The 144 cases constitute a small synthetic dataset.",
    "Grouped validation and additional independent",
    "experiments are necessary before model generalization.",
    "",
    "## Limitations",
    "",
    "All geometry remains hypothetical.",
    "Mixed-flow transitions, pressure flow, overtopping",
    "and hydraulic jumps are not simulated.",
    "",
    "The diagnostic search is finite and numerical.",
    "Independent HEC-RAS benchmarking remains outstanding.",
    "",
    "No engineering approval or actual bridge capacity",
    "is established by these experiments.",
    "",
    "## Research data",
    "",
    "- [Hydraulic diagnostics](hydraulic_diagnostics.csv)",
    "- [Diagnostic summary](diagnostic_summary.csv)",
    "- [PyCaret candidate dataset](pycaret_candidate_dataset.csv)",
    "- [Python source](diagnostics.py)",
    "",
    "## Reproducibility command",
    "",
    "`python research/R58B/diagnostics.py`",
    "",
    "## Figures",
    ""
])

figures = [
    p.stem
    for p in sorted(OUT.glob("R58B_*.png"))
]

for name in figures:

    lines.extend([
        f"![{name}]({name}.png)",
        ""
    ])

(OUT/"README.md").write_text(
    "\n".join(lines),encoding="utf-8"
)

# -------------------------------------------------
# 10. Website report
# -------------------------------------------------

table_rows = "".join(
    "<tr>"
    f"<td>{html.escape(k.replace('_',' '))}</td>"
    f"<td>{v}</td>"
    "</tr>"
    for k,v in counts.items()
)

images = "".join(
    f'<figure><img src="{name}.png" alt="{name}">'
    f'<figcaption>{name.replace("_"," ")} | '
    f'<a href="{name}.pdf">PDF</a> | '
    f'<a href="{name}.svg">SVG</a>'
    '</figcaption></figure>'
    for name in figures
)

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport"
content="width=device-width,initial-scale=1">
<title>Maraval Bridge | R58B Hydraulic Diagnostics</title>
<style>
body{{margin:0;background:#f1f5f9;color:#183247;
font:16px system-ui,sans-serif;line-height:1.65}}
main{{max-width:1100px;margin:auto;padding:25px}}
header{{background:#12334c;color:white;padding:35px;
border-radius:12px}}
section{{background:white;padding:25px;margin:20px 0;
border-radius:12px}}
img{{max-width:100%;height:auto}}
figure{{margin:25px 0}}
table{{width:100%;border-collapse:collapse}}
td,th{{padding:12px;border-bottom:1px solid #ddd}}
a{{color:#17618b}}
.metrics{{display:flex;gap:20px;flex-wrap:wrap}}
.metric{{flex:1;background:#edf3f7;padding:20px}}
.metric strong{{display:block;font-size:32px}}
</style>
</head>
<body><main>
<header>
<p>MARAVAL WTP BRIDGE | RESEARCH PROGRAMME</p>
<h1>R58B - Hydraulic Control and Solver Diagnostics</h1>
<p>Investigation of unresolved subcritical simulations.</p>
</header>
<section class="metrics">
<div class="metric"><strong>144</strong>Scenarios</div>
<div class="metric"><strong>{resolved}</strong>Resolved</div>
<div class="metric"><strong>{unresolved}</strong>Unresolved</div>
</section>
<section>
<h2>Diagnostic findings</h2>
<table>
<tr><th>Category</th><th>Cases</th></tr>
{table_rows}
</table>
</section>
<section>
<h2>Publication figures</h2>
{images}
</section>
<section>
<h2>Research data and machine learning</h2>
<p><a href="hydraulic_diagnostics.csv">
Hydraulic diagnostics</a></p>
<p><a href="diagnostic_summary.csv">
Diagnostic summary</a></p>
<p><a href="pycaret_candidate_dataset.csv">
PyCaret candidate dataset</a></p>
<p><a href="diagnostics.py">Python source code</a></p>
<p><a href="README.md">Technical report</a></p>
</section>
<section>
<h2>Engineering limitations</h2>
<p>Solver resolution is not bridge safety.
No detected numerical root does not prove
physical hydraulic choking.</p>
<p>Independent HEC-RAS comparison and field
validation remain outstanding.</p>
</section>
</main></body></html>"""

(OUT/"index.html").write_text(
    page,encoding="utf-8"
)

print("")
print("R58B COMPUTATION COMPLETE")
print("Original scenario reproduction: PASS")
print("Resolved:",resolved)
print("Unresolved:",unresolved)

for k,v in counts.items():

    print(k,":",v)

print("PyCaret candidate rows:",len(ml_rows))
print("Independent HEC-RAS validation: OUTSTANDING")
