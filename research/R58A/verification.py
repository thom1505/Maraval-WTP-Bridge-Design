import csv
import math
import html
from pathlib import Path
from itertools import product
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]

G = 9.81
LENGTH = 600.0
SLOPE = 0.003
CHANNEL_WIDTH = 30.0

BRIDGE_START = 290.0
BRIDGE_END = 310.0

QREF = 108.694
NREF = 0.035

# -------------------------------------------------
# 1. Hydraulic equations
# -------------------------------------------------

def area(y,b):
    return b*y

def radius(y,b):
    return b*y/(b+2*y)

def velocity(q,y,b):
    return q/area(y,b)

def critical_depth(q,b):
    return (q*q/(G*b*b))**(1/3)

def froude(q,y,b):
    return velocity(q,y,b)/math.sqrt(G*y)

def friction_slope(q,y,b,n):
    return (
        q*n/(area(y,b)*radius(y,b)**(2/3))
    )**2

def bed(x):
    return (LENGTH-x)*SLOPE

def energy(q,y,b,x):
    return bed(x)+y+velocity(q,y,b)**2/(2*G)

def bisect(fn,lo,hi,tol=1e-10):

    flo=fn(lo)
    fhi=fn(hi)

    if abs(flo)<tol:
        return lo

    if abs(fhi)<tol:
        return hi

    if flo*fhi>0:
        raise ValueError("Root not bracketed")

    for _ in range(200):

        mid=(lo+hi)/2
        fm=fn(mid)

        if abs(fm)<tol or hi-lo<tol:
            return mid

        if flo*fm<=0:
            hi=mid
        else:
            lo=mid
            flo=fm

    raise RuntimeError("Bisection failed")

def normal_depth(q,b,n):

    fn=lambda y: friction_slope(q,y,b,n)-SLOPE

    lo=1e-6
    hi=1.0

    while fn(hi)>0:
        hi*=2

    return bisect(fn,lo,hi)

# -------------------------------------------------
# 2. Fixed physical bridge geometry
# -------------------------------------------------

def stations(dx):

    points={
        round(i*dx,8)
        for i in range(round(LENGTH/dx)+1)
    }

    # Preserve the restriction limits for every mesh.
    points.update([
        0.0,LENGTH,
        BRIDGE_START,BRIDGE_END,
        280.0,300.0,320.0
    ])

    return sorted(points)

def width_at(x,opening,blockage):

    if opening is None:
        return CHANNEL_WIDTH

    effective=opening*(1-blockage)

    if BRIDGE_START<=x<=BRIDGE_END:
        return effective

    return CHANNEL_WIDTH

# -------------------------------------------------
# 3. Standard-step hydraulic solver
# -------------------------------------------------

def solve(
    q=QREF,
    opening=20,
    blockage=0,
    n=NREF,
    dx=5,
    boundary=1.0,
    kc=0.3,
    ke=0.5
):

    xs=stations(dx)

    widths={
        x:width_at(x,opening,blockage)
        for x in xs
    }

    yd=normal_depth(q,CHANNEL_WIDTH,n)*boundary

    if froude(q,yd,CHANNEL_WIDTH)>=1:

        return [],"unsupported_boundary"

    depths={xs[-1]:yd}
    residuals={xs[-1]:0.0}

    for i in range(len(xs)-2,-1,-1):

        xu=xs[i]
        xd=xs[i+1]

        distance=xd-xu

        bu=widths[xu]
        bd=widths[xd]

        yd=depths[xd]

        vd=velocity(q,yd,bd)
        ed=energy(q,yd,bd,xd)

        sfd=friction_slope(q,yd,bd,n)

        k=0.0

        if bd<bu:
            k=kc

        if bd>bu:
            k=ke

        def balance(y):

            vu=velocity(q,y,bu)

            sfu=friction_slope(q,y,bu,n)

            hf=distance*(sfu+sfd)/2

            hl=k*abs(vu*vu-vd*vd)/(2*G)

            return energy(q,y,bu,xu)-ed-hf-hl

        yc=critical_depth(q,bu)

        lo=yc*(1+1e-7)
        hi=max(30.0,yd*5,lo*5)

        previous=lo
        fp=balance(previous)

        roots=[]

        for j in range(1,401):

            current=lo*(hi/lo)**(j/400)

            fc=balance(current)

            if fp*fc<=0:

                roots.append(
                    bisect(balance,previous,current)
                )

            previous=current
            fp=fc

        if not roots:

            return [],f"unresolved_at_{xu:.2f}m"

        y=max(roots)

        if froude(q,y,bu)>=1:

            return [],f"non_subcritical_at_{xu:.2f}m"

        residual=abs(balance(y))

        if residual>1e-6:

            raise RuntimeError(
                "Energy residual exceeds tolerance"
            )

        depths[xu]=y
        residuals[xu]=residual

    rows=[]

    for x in xs:

        y=depths[x]
        b=widths[x]

        rows.append({
            "station_m":x,
            "bed_relative_m":bed(x),
            "width_m":b,
            "depth_m":y,
            "water_surface_relative_m":bed(x)+y,
            "velocity_ms":velocity(q,y,b),
            "froude":froude(q,y,b),
            "energy_grade_relative_m":energy(q,y,b,x),
            "energy_residual_m":residuals[x]
        })

    return rows,"solved"

# -------------------------------------------------
# 4. Paired comparison
# -------------------------------------------------

def compare(**parameters):

    restricted,status=solve(**parameters)

    base_parameters=dict(parameters)
    base_parameters["opening"]=None
    base_parameters["blockage"]=0

    baseline,base_status=solve(**base_parameters)

    result={
        **parameters,
        "status":status,
        "baseline_status":base_status,
        "afflux_at_280m_m":None,
        "maximum_upstream_afflux_m":None,
        "bridge_depth_m":None,
        "maximum_velocity_ms":None,
        "maximum_froude":None,
        "maximum_energy_residual_m":None
    }

    if status!="solved" or base_status!="solved":

        return result,[]

    reference={
        r["station_m"]:r
        for r in baseline
    }

    for r in restricted:

        x=r["station_m"]

        r["baseline_water_surface_relative_m"]=(
            reference[x]["water_surface_relative_m"]
        )

        r["conditional_afflux_m"]=(
            r["water_surface_relative_m"]
            -reference[x]["water_surface_relative_m"]
        )

    upstream=[
        r for r in restricted
        if r["station_m"]<BRIDGE_START
    ]

    at280=next(
        r for r in restricted
        if r["station_m"]==280
    )

    at300=next(
        r for r in restricted
        if r["station_m"]==300
    )

    result.update({
        "afflux_at_280m_m":
            at280["conditional_afflux_m"],
        "maximum_upstream_afflux_m":
            max(r["conditional_afflux_m"] for r in upstream),
        "bridge_depth_m":at300["depth_m"],
        "maximum_velocity_ms":
            max(r["velocity_ms"] for r in restricted),
        "maximum_froude":
            max(r["froude"] for r in restricted),
        "maximum_energy_residual_m":
            max(r["energy_residual_m"] for r in restricted)
    })

    return result,restricted

def write_csv(name,rows):

    if not rows:
        raise RuntimeError(f"No rows for {name}")

    fields=list(dict.fromkeys(
        k for row in rows for k in row
    ))

    with open(
        OUT/name,"w",newline="",encoding="utf-8"
    ) as f:

        writer=csv.DictWriter(f,fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

# -------------------------------------------------
# 5. Analytical verification
# -------------------------------------------------

checks=[]

for dx in [2.5,5,10,20]:

    profile,status=solve(
        opening=None,dx=dx
    )

    assert status=="solved"

    yn=normal_depth(QREF,CHANNEL_WIDTH,NREF)

    error=max(
        abs(r["depth_m"]-yn)
        for r in profile
    )

    assert error<1e-5

    checks.append({
        "test":"uniform_flow",
        "spacing_m":dx,
        "maximum_error_m":error,
        "status":"PASS"
    })

    result,_=compare(
        q=QREF,
        opening=30,
        blockage=0,
        n=NREF,
        dx=dx,
        boundary=1.0,
        kc=0.3,
        ke=0.5
    )

    assert result["status"]=="solved"

    error=abs(result["maximum_upstream_afflux_m"])

    assert error<1e-6

    checks.append({
        "test":"unrestricted_equivalence",
        "spacing_m":dx,
        "maximum_error_m":error,
        "status":"PASS"
    })

write_csv("verification_checks.csv",checks)

print("Analytical verification: PASS")

# -------------------------------------------------
# 6. Retrieve original R58 reference results
# -------------------------------------------------

old_summary=ROOT/"research/R58/scenario_summary.csv"

old_reference=[]

if old_summary.exists():

    with open(
        old_summary,encoding="utf-8-sig"
    ) as f:

        for r in csv.DictReader(f):

            if (
                float(r["discharge_m3s"])==QREF
                and float(r["nominal_opening_m"])==20
                and float(r["manning_n"])==NREF
            ):

                old_reference.append(r)

if old_reference:

    write_csv(
        "R58_original_reference_results.csv",
        old_reference
    )

# -------------------------------------------------
# 7. Mesh convergence investigation
# -------------------------------------------------

mesh=[]
mesh_profiles=[]

for dx,b,blockage in product(
    [2.5,5,10,20],
    [15,20,25,30],
    [0,0.10,0.25,0.40]
):

    result,profile=compare(
        q=QREF,
        opening=b,
        blockage=blockage,
        n=NREF,
        dx=dx,
        boundary=1.0,
        kc=0.3,
        ke=0.5
    )

    mesh.append(result)

    for r in profile:

        mesh_profiles.append({
            "spacing_m":dx,
            "opening_m":b,
            "blockage":blockage,
            **r
        })

finest={
    (r["opening"],r["blockage"]):r
    for r in mesh
    if r["dx"]==2.5
}

for r in mesh:

    ref=finest[(r["opening"],r["blockage"])]

    a=r["afflux_at_280m_m"]
    b=ref["afflux_at_280m_m"]

    r["difference_from_finest_m"]=(
        None if a is None or b is None
        else abs(a-b)
    )

write_csv("mesh_convergence.csv",mesh)

if mesh_profiles:

    write_csv("mesh_profiles.csv",mesh_profiles)

# -------------------------------------------------
# 8. Parameter sensitivity
# -------------------------------------------------

reference={
    "q":QREF,
    "opening":20,
    "blockage":0,
    "n":NREF,
    "dx":5,
    "boundary":1.0,
    "kc":0.3,
    "ke":0.5
}

variables={
    "q":[75.366,108.694,131.304,146.911],
    "opening":[15,20,25,30],
    "blockage":[0,0.10,0.25,0.40],
    "n":[0.025,0.030,0.035,0.040,0.045],
    "boundary":[0.8,0.9,1.0,1.1,1.2],
    "kc":[0.1,0.3,0.5],
    "ke":[0.3,0.5,0.7]
}

sensitivity=[]

for variable,values in variables.items():

    for value in values:

        params=dict(reference)
        params[variable]=value

        result,_=compare(**params)

        sensitivity.append({
            "variable":variable,
            "tested_value":value,
            **result
        })

write_csv("parameter_sensitivity.csv",sensitivity)

# -------------------------------------------------
# 9. Combined uncertainty experiment
# -------------------------------------------------

combined=[]

for q,n,boundary,blockage in product(
    [75.366,108.694,131.304,146.911],
    [0.025,0.035,0.045],
    [0.8,1.0,1.2],
    [0,0.10,0.25,0.40]
):

    result,_=compare(
        q=q,
        opening=20,
        blockage=blockage,
        n=n,
        dx=5,
        boundary=boundary,
        kc=0.3,
        ke=0.5
    )

    combined.append(result)

write_csv("combined_uncertainty.csv",combined)

# -------------------------------------------------
# 10. Publication graphics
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

def numeric(value):

    return float("nan") if value is None else value

# Mesh convergence

fig,ax=plt.subplots(figsize=(9,6))

for b in [15,20,25,30]:

    rows=sorted(
        [
            r for r in mesh
            if r["opening"]==b
            and r["blockage"]==0
        ],
        key=lambda r:r["dx"]
    )

    ax.plot(
        [r["dx"] for r in rows],
        [
            numeric(r["afflux_at_280m_m"])
            for r in rows
        ],
        marker="o",
        label=f"{b} m"
    )

ax.set_xlabel("Nominal computational spacing (m)")
ax.set_ylabel("Conditional afflux at station 280 m (m)")
ax.set_title("R58A: Mesh Sensitivity")
ax.grid(alpha=0.25)
ax.legend()

save(fig,"R58A_01_Mesh_Convergence")

# Sensitivity panels

labels={
    "q":"Discharge (m3/s)",
    "opening":"Opening width (m)",
    "blockage":"Effective width loss (fraction)",
    "n":"Manning roughness",
    "boundary":"Downstream depth multiplier",
    "kc":"Contraction coefficient",
    "ke":"Expansion coefficient"
}

for variable in variables:

    rows=[
        r for r in sensitivity
        if r["variable"]==variable
    ]

    fig,ax=plt.subplots(figsize=(8,5))

    ax.plot(
        [r["tested_value"] for r in rows],
        [
            numeric(r["afflux_at_280m_m"])
            for r in rows
        ],
        marker="o"
    )

    ax.set_xlabel(labels[variable])
    ax.set_ylabel("Conditional afflux at 280 m (m)")
    ax.set_title(
        "R58A: Sensitivity to "+labels[variable]
    )

    ax.grid(alpha=0.25)

    save(fig,f"R58A_Sensitivity_{variable}")

# Combined scenario envelope

fig,ax=plt.subplots(figsize=(9,6))

for blockage in [0,0.10,0.25,0.40]:

    rows=[
        r for r in combined
        if r["blockage"]==blockage
        and r["afflux_at_280m_m"] is not None
    ]

    if rows:

        ax.scatter(
            [r["q"] for r in rows],
            [r["afflux_at_280m_m"] for r in rows],
            alpha=0.55,
            label=f"{blockage*100:.0f}% width loss"
        )

ax.set_xlabel("Discharge (m3/s)")
ax.set_ylabel("Conditional afflux at 280 m (m)")
ax.set_title("R58A: Combined Parameter Sensitivity")
ax.grid(alpha=0.25)

if ax.get_legend_handles_labels()[0]:
    ax.legend()

save(fig,"R58A_02_Uncertainty_Envelope")

# -------------------------------------------------
# 11. Research findings
# -------------------------------------------------

def fmt(value):

    return (
        "Unresolved"
        if value is None
        else f"{value:.4f}"
    )

def solved_count(rows):

    return sum(
        r["status"]=="solved"
        and r["baseline_status"]=="solved"
        for r in rows
    )

mesh_solved=solved_count(mesh)
sensitivity_solved=solved_count(sensitivity)
combined_solved=solved_count(combined)

reference_result,_=compare(**reference)

mesh_reference=sorted(
    [
        r for r in mesh
        if r["opening"]==20
        and r["blockage"]==0
    ],
    key=lambda r:r["dx"]
)

lines=[
    "# R58A - Numerical Verification and Uncertainty",
    "",
    "## Executive summary",
    "",
    f"- Mesh comparisons: {len(mesh)}",
    f"- Solved mesh comparisons: {mesh_solved}",
    f"- Individual sensitivity tests: {len(sensitivity)}",
    f"- Solved sensitivity tests: {sensitivity_solved}",
    f"- Combined uncertainty cases: {len(combined)}",
    f"- Solved combined cases: {combined_solved}",
    f"- Analytical verification checks: {len(checks)} PASS",
    "",
    "## Reference 20 m opening",
    "",
    "Q = 108.694 m3/s; n = 0.035.",
    "",
    "| Nominal spacing (m) | Afflux at 280 m (m) | Difference from finest mesh (m) | Status |",
    "|---:|---:|---:|---|"
]

for r in mesh_reference:

    lines.append(
        f"| {r['dx']} "
        f"| {fmt(r['afflux_at_280m_m'])} "
        f"| {fmt(r['difference_from_finest_m'])} "
        f"| {r['status']} |"
    )

lines.extend([
    "",
    "## Hydraulic methodology",
    "",
    "A steady-state one-dimensional standard-step model",
    "calculates water surface elevations using Manning",
    "friction and local velocity-head transition losses.",
    "",
    "The hypothetical bridge restriction occupies stations",
    "290 to 310 m. Its limits are retained in every mesh.",
    "The 20 m longitudinal restriction length is an",
    "experimental assumption, not a surveyed bridge dimension.",
    "",
    "Afflux is evaluated at a fixed station of 280 m",
    "to permit comparisons across computational meshes.",
    "",
    "## Interpretation of convergence",
    "",
    "The finest tested spacing is used as a numerical",
    "comparison reference, not as an exact solution.",
    "The mesh contains fixed additional stations and is",
    "therefore not uniformly spaced throughout the reach.",
    "The discrete representation of abrupt width changes",
    "also remains sensitive to adjacent section spacing.",
    "These results constitute a mesh-sensitivity study,",
    "not proof of formal asymptotic convergence.",
    "",
    "## Uncertainty assessment",
    "",
    "The combined experiment varies discharge, roughness,",
    "downstream depth and effective width loss.",
    "The resulting envelope is conditional on selected",
    "parameter values and is not a probabilistic confidence interval.",
    "",
    "## Relationship to R58",
    "",
    "Original R58 results are retained separately.",
    "R58A uses a revised restriction representation.",
    "Differences between R58 and R58A cannot be attributed",
    "solely to numerical resolution.",
    "",
    "## Engineering limitations",
    "",
    "All geometry and boundary conditions are hypothetical.",
    "The model does not establish actual flood elevations,",
    "approved bridge capacity or safe freeboard.",
    "No pressure flow, overtopping or hydraulic jump is modelled.",
    "Unresolved cases are retained without fabricated values.",
    "Independent HEC-RAS benchmarking and field validation",
    "remain outstanding.",
    "",
    "## Reproducibility",
    "",
    "- [Python source](verification.py)",
    "- [Verification checks](verification_checks.csv)",
    "- [Mesh convergence](mesh_convergence.csv)",
    "- [Parameter sensitivity](parameter_sensitivity.csv)",
    "- [Combined uncertainty](combined_uncertainty.csv)",
    "",
    "Run `python verification.py`.",
    "",
    "## Research figures",
    ""
])

figures=[
    "R58A_01_Mesh_Convergence",
    "R58A_02_Uncertainty_Envelope"
]+[
    f"R58A_Sensitivity_{v}"
    for v in variables
]

for name in figures:

    lines.extend([f"![{name}]({name}.png)",""])

(OUT/"README.md").write_text(
    "\n".join(lines),encoding="utf-8"
)

# -------------------------------------------------
# 12. Website report
# -------------------------------------------------

table_rows="".join(
    "<tr>"
    f"<td>{r['dx']}</td>"
    f"<td>{fmt(r['afflux_at_280m_m'])}</td>"
    f"<td>{fmt(r['difference_from_finest_m'])}</td>"
    f"<td>{html.escape(r['status'])}</td>"
    "</tr>"
    for r in mesh_reference
)

images="".join(
    f'<figure><img src="{name}.png" alt="{name}">'
    f'<figcaption>{name.replace("_"," ")} | '
    f'<a href="{name}.pdf">PDF</a> | '
    f'<a href="{name}.svg">SVG</a>'
    '</figcaption></figure>'
    for name in figures
)

page=f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport"
content="width=device-width,initial-scale=1">
<title>Maraval WTP Bridge | R58A Verification</title>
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
<h1>R58A - Numerical Verification and Uncertainty</h1>
<p>Mesh sensitivity, analytical verification and hydraulic
parameter uncertainty.</p>
</header>
<section class="metrics">
<div class="metric"><strong>{len(mesh)}</strong>
Mesh comparisons</div>
<div class="metric"><strong>{len(sensitivity)}</strong>
Sensitivity tests</div>
<div class="metric"><strong>{len(combined)}</strong>
Combined cases</div>
</section>
<section>
<h2>Reference 20 m opening</h2>
<p>Conditional results for Q = 108.694 m3/s.</p>
<table>
<tr><th>Spacing (m)</th><th>Afflux (m)</th>
<th>Difference from finest mesh (m)</th><th>Status</th></tr>
{table_rows}
</table>
</section>
<section>
<h2>Publication figures</h2>
{images}
</section>
<section>
<h2>Research datasets</h2>
<p><a href="verification_checks.csv">Verification checks</a></p>
<p><a href="mesh_convergence.csv">Mesh sensitivity</a></p>
<p><a href="parameter_sensitivity.csv">Parameter sensitivity</a></p>
<p><a href="combined_uncertainty.csv">Combined uncertainty</a></p>
<p><a href="verification.py">Python source code</a></p>
</section>
<section>
<h2>Engineering limitations</h2>
<p>Hypothetical geometry and boundary conditions.
The uncertainty envelope is not a confidence interval.
Numerical checks do not constitute physical validation.
Independent HEC-RAS comparison remains outstanding.</p>
</section>
</main></body></html>"""

(OUT/"index.html").write_text(
    page,encoding="utf-8"
)

print("")
print("R58A COMPUTATION COMPLETE")
print("Analytical checks:",len(checks),"PASS")
print("Mesh cases:",len(mesh))
print("Solved mesh cases:",mesh_solved)
print("Sensitivity cases:",len(sensitivity))
print("Solved sensitivity cases:",sensitivity_solved)
print("Combined cases:",len(combined))
print("Solved combined cases:",combined_solved)
print("Unresolved combined cases:",len(combined)-combined_solved)
print("Original R58 reference rows:",len(old_reference))

print("")
print("20 M OPENING - MESH SENSITIVITY")

for r in mesh_reference:

    print(
        "Spacing:",r["dx"],
        "Afflux:",fmt(r["afflux_at_280m_m"]),
        "Difference:",fmt(r["difference_from_finest_m"]),
        "Status:",r["status"]
    )

print("")
print("Reference afflux:",
      fmt(reference_result["afflux_at_280m_m"]))

print("Reference bridge depth:",
      fmt(reference_result["bridge_depth_m"]))

print("Reference maximum velocity:",
      fmt(reference_result["maximum_velocity_ms"]))

print("Independent HEC-RAS validation: OUTSTANDING")
