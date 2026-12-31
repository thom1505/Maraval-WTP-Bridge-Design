import csv
import math
from pathlib import Path
from itertools import product

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parent

G = 9.81
LENGTH = 600
DX = 10
BRIDGE = 300
SLOPE = 0.003
CHANNEL_WIDTH = 30

QS = [75.366,108.694,131.304,146.911]
WIDTHS = [15,20,25,30]
BLOCKAGES = [0,0.10,0.25,0.40]
ROUGHNESS = [0.025,0.035,0.045]

STATIONS = list(range(0,LENGTH+DX,DX))

def geometry(y,b):
    area = b*y
    perimeter = b+2*y
    radius = area/perimeter
    return area,radius

def velocity(q,y,b):
    return q/(b*y)

def critical(q,b):
    return (q*q/(G*b*b))**(1/3)

def froude(q,y,b):
    return velocity(q,y,b)/math.sqrt(G*y)

def friction(q,y,b,n):
    a,r = geometry(y,b)
    return (q*n/(a*r**(2/3)))**2

def energy(q,y,b,z):
    return z+y+velocity(q,y,b)**2/(2*G)

def bed(x):
    return (LENGTH-x)*SLOPE

def bisect(fn,lo,hi):
    flo = fn(lo)
    fhi = fn(hi)

    if abs(flo)<1e-10:
        return lo

    if abs(fhi)<1e-10:
        return hi

    if flo*fhi>0:
        raise ValueError("Root not bracketed")

    for _ in range(200):
        mid = (lo+hi)/2
        fm = fn(mid)

        if abs(fm)<1e-10 or hi-lo<1e-10:
            return mid

        if flo*fm<=0:
            hi=mid
        else:
            lo=mid
            flo=fm

    raise RuntimeError("Root convergence failed")

def normal_depth(q,b,n):
    lo=1e-6
    hi=1

    fn=lambda y: friction(q,y,b,n)-SLOPE

    while fn(hi)>0:
        hi*=2

    return bisect(fn,lo,hi)

def solve_profile(q,n,opening=None,blockage=0):

    widths={
        x:CHANNEL_WIDTH for x in STATIONS
    }

    if opening is not None:
        widths[BRIDGE]=opening*(1-blockage)

    downstream_depth=normal_depth(
        q,CHANNEL_WIDTH,n
    )

    if downstream_depth<=critical(q,CHANNEL_WIDTH):
        return [],"unsupported_downstream_regime"

    depths={LENGTH:downstream_depth}
    residuals={LENGTH:0.0}

    for x in reversed(STATIONS[:-1]):

        xd=x+DX

        bd=widths[xd]
        bu=widths[x]

        yd=depths[xd]

        ed=energy(q,yd,bd,bed(xd))
        vd=velocity(q,yd,bd)
        sfd=friction(q,yd,bd,n)

        # Hypothetical local transition coefficients.
        # Flow direction is from x=0 to x=600.

        if bd<bu:
            k=0.3
        elif bd>bu:
            k=0.5
        else:
            k=0

        def balance(y):

            vu=velocity(q,y,bu)
            sfu=friction(q,y,bu,n)

            hf=DX*(sfu+sfd)/2

            hl=k*abs(vu*vu-vd*vd)/(2*G)

            return (
                energy(q,y,bu,bed(x))
                -ed-hf-hl
            )

        yc=critical(q,bu)

        # Search for subcritical roots only.
        # Unresolved cases are retained, not fabricated.

        lo=yc*(1+1e-7)
        hi=max(30,yd*4,lo*4)

        candidates=[]
        previous=lo
        fp=balance(previous)

        for i in range(1,301):

            current=lo*(hi/lo)**(i/300)
            fc=balance(current)

            if fp*fc<=0:
                candidates.append(
                    bisect(balance,previous,current)
                )

            previous=current
            fp=fc

        if not candidates:
            return [],f"unresolved_at_station_{x}"

        y=max(candidates)

        if froude(q,y,bu)>=1:
            return [],f"non_subcritical_at_{x}"

        residual=abs(balance(y))

        if residual>1e-6:
            raise RuntimeError(
                "Energy residual exceeds tolerance"
            )

        depths[x]=y
        residuals[x]=residual

    rows=[]

    for x in STATIONS:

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
            "energy_grade_relative_m":
                energy(q,y,b,bed(x)),
            "energy_residual_m":residuals[x]
        })

    return rows,"solved"

def write_csv(name,rows):

    if not rows:
        raise RuntimeError(f"No data for {name}")

    with open(
        OUT/name,"w",newline="",encoding="utf-8"
    ) as f:

        writer=csv.DictWriter(
            f,fieldnames=list(rows[0])
        )

        writer.writeheader()
        writer.writerows(rows)

# Analytical uniform-flow benchmark

baseline={}

for q,n in product(QS,ROUGHNESS):

    profile,status=solve_profile(q,n)

    assert status=="solved"

    yn=normal_depth(q,CHANNEL_WIDTH,n)

    maximum_error=max(
        abs(r["depth_m"]-yn)
        for r in profile
    )

    assert maximum_error<1e-5

    baseline[(q,n)]=profile

print("Uniform-flow benchmark: PASS")

summary=[]
profiles=[]

for q,b,blockage,n in product(
    QS,WIDTHS,BLOCKAGES,ROUGHNESS
):

    restricted,status=solve_profile(
        q,n,b,blockage
    )

    base=baseline[(q,n)]

    scenario={
        "discharge_m3s":q,
        "nominal_opening_m":b,
        "width_loss_pct":blockage*100,
        "effective_width_m":b*(1-blockage),
        "manning_n":n
    }

    max_afflux=None
    upstream_afflux=None
    bridge_depth=None
    max_velocity=None

    if status=="solved":

        differences=[]

        for r,ref in zip(restricted,base):

            delta=(
                r["water_surface_relative_m"]
                -ref["water_surface_relative_m"]
            )

            profiles.append({
                **scenario,
                **r,
                "baseline_water_surface_relative_m":
                    ref["water_surface_relative_m"],
                "conditional_afflux_m":delta
            })

            if r["station_m"]<BRIDGE:
                differences.append(delta)

            if r["station_m"]==BRIDGE-DX:
                upstream_afflux=delta

            if r["station_m"]==BRIDGE:
                bridge_depth=r["depth_m"]

        max_afflux=max(differences)

        max_velocity=max(
            r["velocity_ms"] for r in restricted
        )

        # No restriction must reproduce the baseline.

        if b==CHANNEL_WIDTH and blockage==0:
            assert max(
                abs(
                    r["water_surface_relative_m"]
                    -ref["water_surface_relative_m"]
                )
                for r,ref in zip(restricted,base)
            )<1e-6

    summary.append({
        **scenario,
        "status":status,
        "maximum_upstream_afflux_m":max_afflux,
        "afflux_10m_upstream_m":upstream_afflux,
        "bridge_depth_m":bridge_depth,
        "maximum_velocity_ms":max_velocity,
        "conditional_depth_plus_1m_freeboard_m":
            None if bridge_depth is None
            else bridge_depth+1
    })

assert len(summary)==192

write_csv("scenario_summary.csv",summary)
write_csv("longitudinal_profiles.csv",profiles)

solved=sum(r["status"]=="solved" for r in summary)
unresolved=len(summary)-solved

# Publication graphics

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

def select_profile(b,blockage):

    return [
        r for r in profiles
        if r["discharge_m3s"]==108.694
        and r["nominal_opening_m"]==b
        and r["width_loss_pct"]==blockage
        and r["manning_n"]==0.035
    ]

# Figure 1: Longitudinal water surface

fig,ax=plt.subplots(figsize=(11,6))

base=baseline[(108.694,0.035)]

ax.plot(
    STATIONS,
    [bed(x) for x in STATIONS],
    color="saddlebrown",
    linewidth=2,
    label="Hypothetical river bed"
)

ax.plot(
    STATIONS,
    [r["water_surface_relative_m"] for r in base],
    linestyle="--",
    color="black",
    label="Without restriction"
)

for b in WIDTHS:

    p=select_profile(b,0)

    if p:
        ax.plot(
            [r["station_m"] for r in p],
            [r["water_surface_relative_m"] for r in p],
            label=f"{b} m opening"
        )

ax.axvline(
    BRIDGE,color="grey",linestyle=":",
    label="Trial bridge location"
)

ax.set_xlabel("Distance downstream (m)")
ax.set_ylabel("Relative elevation (m)")
ax.set_title("R58: Longitudinal Water Surface Profiles")
ax.grid(alpha=0.25)
ax.legend()

save(fig,"R58_01_Water_Surface")

# Figure 2: Afflux and width loss

fig,ax=plt.subplots(figsize=(9,6))

for b in WIDTHS:

    p=[
        r for r in summary
        if r["discharge_m3s"]==108.694
        and r["nominal_opening_m"]==b
        and r["manning_n"]==0.035
    ]

    ax.plot(
        [r["width_loss_pct"] for r in p],
        [
            float("nan")
            if r["maximum_upstream_afflux_m"] is None
            else r["maximum_upstream_afflux_m"]
            for r in p
        ],
        marker="o",label=f"{b} m opening"
    )

ax.set_xlabel("Assumed effective width loss (%)")
ax.set_ylabel("Maximum conditional upstream afflux (m)")
ax.set_title("R58: Afflux and Opening Sensitivity")
ax.grid(alpha=0.25)
ax.legend()

save(fig,"R58_02_Afflux")

# Figure 3: Hydraulic grade lines

fig,ax=plt.subplots(figsize=(11,6))

p=select_profile(20,0)

if p:

    ax.plot(
        [r["station_m"] for r in p],
        [r["energy_grade_relative_m"] for r in p],
        label="Energy grade line"
    )

    ax.plot(
        [r["station_m"] for r in p],
        [r["water_surface_relative_m"] for r in p],
        label="Water surface"
    )

ax.plot(
    STATIONS,[bed(x) for x in STATIONS],
    label="River bed"
)

ax.axvline(BRIDGE,color="grey",linestyle=":")

ax.set_xlabel("Distance downstream (m)")
ax.set_ylabel("Relative elevation (m)")
ax.set_title("R58: Trial 20 m Opening")
ax.grid(alpha=0.25)
ax.legend()

save(fig,"R58_03_Energy_Grade")

# Figure 4: Velocity profiles

fig,ax=plt.subplots(figsize=(11,6))

for blockage in [0,10,25,40]:

    p=select_profile(20,blockage)

    if p:
        ax.plot(
            [r["station_m"] for r in p],
            [r["velocity_ms"] for r in p],
            label=f"{blockage}% width loss"
        )

ax.axvline(BRIDGE,color="grey",linestyle=":")
ax.set_xlabel("Distance downstream (m)")
ax.set_ylabel("Velocity (m/s)")
ax.set_title("R58: Velocity Through Trial 20 m Opening")
ax.grid(alpha=0.25)

if ax.get_legend_handles_labels()[0]:
    ax.legend()

save(fig,"R58_04_Velocity")

# Figure 5: Conditional upstream afflux profiles

fig,ax=plt.subplots(figsize=(11,6))

for blockage in [0,10,25,40]:

    p=select_profile(20,blockage)

    p=[
        r for r in p
        if r["station_m"]<BRIDGE
    ]

    if p:
        ax.plot(
            [r["station_m"] for r in p],
            [r["conditional_afflux_m"] for r in p],
            label=f"{blockage}% width loss"
        )

ax.set_xlabel("Distance downstream (m)")
ax.set_ylabel("Conditional afflux (m)")
ax.set_title("R58: Upstream Backwater Response")
ax.grid(alpha=0.25)

if ax.get_legend_handles_labels()[0]:
    ax.legend()

save(fig,"R58_05_Backwater")

# Research report

reference=[
    r for r in summary
    if r["discharge_m3s"]==108.694
    and r["manning_n"]==0.035
    and r["nominal_opening_m"]==20
]

def fmt(x):
    return "Unresolved" if x is None else f"{x:.3f}"

lines=[
    "# R58 - Longitudinal Hydraulic Profiles and Afflux",
    "",
    "## Results",
    "",
    f"- Paired comparison scenarios: {len(summary)}",
    f"- Solved restricted profiles: {solved}",
    f"- Unresolved profiles: {unresolved}",
    f"- Profile data rows: {len(profiles)}",
    "- Uniform-flow benchmark: PASS",
    "- Unrestricted-channel equivalence: PASS",
    "- Solved energy residuals: below 1e-6 m",
    "",
    "## Reference 20 m opening",
    "",
    "Q = 108.694 m3/s; Manning n = 0.035.",
    "",
    "| Width loss (%) | Afflux (m) | Bridge depth (m) | Maximum velocity (m/s) |",
    "|---:|---:|---:|---:|"
]

for r in reference:

    lines.append(
        f"| {r['width_loss_pct']:.0f} "
        f"| {fmt(r['maximum_upstream_afflux_m'])} "
        f"| {fmt(r['bridge_depth_m'])} "
        f"| {fmt(r['maximum_velocity_ms'])} |"
    )

lines.extend([
    "",
    "## Numerical methodology",
    "",
    "Steady one-dimensional standard-step energy balance.",
    "Manning friction losses averaged over adjacent sections.",
    "Local transition losses based on velocity head differences.",
    "Subcritical roots located by scanning and bisection.",
    "The downstream boundary is hypothetical normal depth.",
    "All elevations are relative to an arbitrary datum.",
    "",
    "## Limitations",
    "",
    "The 600 m reach, rectangular sections, 30 m approach",
    "width, 0.003 bed slope and bridge station are hypothetical.",
    "The opening restriction is represented at one section.",
    "Contraction and expansion coefficients are assumed.",
    "Unresolved cases do not establish actual bridge failure.",
    "No pressure flow, overtopping, hydraulic jump, pier drag",
    "or surveyed floodplain geometry is represented.",
    "The 1 m clearance calculation is a local depth allowance,",
    "not a verified bridge soffit elevation.",
    "This is not an independent HEC-RAS validation.",
    "No design discharge or construction approval is established.",
    "",
    "## Reproducibility",
    "",
    "Run `python standard_step.py`.",
    "",
    "- [Scenario summary](scenario_summary.csv)",
    "- [Longitudinal profiles](longitudinal_profiles.csv)",
    "- [Python source](standard_step.py)",
    "",
    "## Publication figures",
    ""
])

figures=[
    "R58_01_Water_Surface",
    "R58_02_Afflux",
    "R58_03_Energy_Grade",
    "R58_04_Velocity",
    "R58_05_Backwater"
]

for name in figures:
    lines.extend([f"![{name}]({name}.png)",""])

(OUT/"README.md").write_text(
    "\n".join(lines),encoding="utf-8"
)

# Standalone web report

table_rows="".join(
    "<tr>"
    f"<td>{r['width_loss_pct']:.0f}%</td>"
    f"<td>{fmt(r['maximum_upstream_afflux_m'])}</td>"
    f"<td>{fmt(r['bridge_depth_m'])}</td>"
    f"<td>{fmt(r['maximum_velocity_ms'])}</td>"
    "</tr>"
    for r in reference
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
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Maraval Bridge | R58 Hydraulic Profiles</title>
<style>
body{{margin:0;background:#f1f5f9;color:#183247;
font:16px system-ui,sans-serif;line-height:1.6}}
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
.metric{{flex:1;padding:20px;background:#eaf1f6}}
.metric strong{{display:block;font-size:32px}}
</style>
</head>
<body><main>
<header>
<p>MARAVAL WTP BRIDGE | RESEARCH PROGRAMME</p>
<h1>R58 - Longitudinal Hydraulic Profiles</h1>
<p>Standard-step energy balance and conditional bridge afflux.</p>
</header>
<section class="metrics">
<div class="metric"><strong>192</strong>Paired scenarios</div>
<div class="metric"><strong>{solved}</strong>Solved profiles</div>
<div class="metric"><strong>{unresolved}</strong>Unresolved</div>
</section>
<section>
<h2>Trial 20 m bridge opening</h2>
<p>Reference discharge: 108.694 m3/s.</p>
<table>
<tr><th>Width loss</th><th>Afflux (m)</th>
<th>Depth (m)</th><th>Velocity (m/s)</th></tr>
{table_rows}
</table>
</section>
<section>
<h2>Hydraulic research figures</h2>
{images}
</section>
<section>
<h2>Research data</h2>
<p><a href="scenario_summary.csv">Scenario summary</a></p>
<p><a href="longitudinal_profiles.csv">Longitudinal profiles</a></p>
<p><a href="standard_step.py">Reproducible Python code</a></p>
</section>
<section>
<h2>Engineering limitations</h2>
<p>Hypothetical geometry and relative elevations only.
Not a calibrated HEC-RAS model or an approved bridge design.
Unresolved cases are not predictions of actual failure.</p>
</section>
</main></body></html>"""

(OUT/"index.html").write_text(
    page,encoding="utf-8"
)

print("R58 COMPUTATION COMPLETE")
print("Paired scenarios:",len(summary))
print("Solved profiles:",solved)
print("Unresolved profiles:",unresolved)
print("Profile rows:",len(profiles))
print("Numerical checks: PASS")

for r in reference:
    print(
        "20m opening:",
        r["width_loss_pct"],
        "% width loss;",
        "afflux =",fmt(r["maximum_upstream_afflux_m"]),
        "m"
    )


# R58 METHODOLOGY PRESERVATION

import re as _documentation_re

_method_file = OUT / "METHODOLOGY.md"

if _method_file.exists():

    _method = _method_file.read_text(
        encoding="utf-8-sig"
    ).strip()

    _report = OUT / "README.md"

    _text = _report.read_text(
        encoding="utf-8-sig"
    )

    _pattern = (
        r"(?ms)^## (?:Numerical methodology|"
        r"Hydraulic Modelling Methodology)\s*\n"
        r".*?(?=^## Reproducibility)"
    )

    _updated, _count = _documentation_re.subn(
        _pattern,
        lambda m: _method + "\n\n",
        _text,
        count=1
    )

    if _count != 1:
        raise RuntimeError(
            "Methodology preservation failed"
        )

    _report.write_text(
        _updated, encoding="utf-8"
    )

    _web = OUT / "index.html"

    if _web.exists():

        _page = _web.read_text(
            encoding="utf-8-sig"
        )

        if "R58-METHODOLOGY-LINK" not in _page:

            _link = (
                '<section id="methodology">'
                '<!-- R58-METHODOLOGY-LINK -->'
                '<h2>Hydraulic Modelling Methodology</h2>'
                '<p>Read the detailed hydraulic formulation, '
                'numerical methods, boundary conditions '
                'and engineering limitations.</p>'
                '<p><a href="methodology.html">'
                'Read full methodology</a></p>'
                '</section>'
            )

            _page = _page.replace(
                "</main>", _link + "</main>", 1
            )

            _web.write_text(
                _page, encoding="utf-8"
            )

