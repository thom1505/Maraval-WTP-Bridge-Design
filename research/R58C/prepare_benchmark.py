import ast
import csv
import math
import html
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]

SOURCE = ROOT / "research/R58A/verification.py"

if not SOURCE.exists():
    raise FileNotFoundError(SOURCE)

# Load hydraulic functions without rerunning R58A.

tree = ast.parse(
    SOURCE.read_text(encoding="utf-8-sig")
)

prefix = []

for node in tree.body:

    if isinstance(node,ast.For):
        break

    prefix.append(node)

namespace = {
    "__file__":str(SOURCE),
    "__name__":"r58a_reference"
}

exec(
    compile(
        ast.Module(
            body=prefix,
            type_ignores=[]
        ),
        str(SOURCE),
        "exec"
    ),
    namespace
)

solve = namespace["solve"]
compare = namespace["compare"]
normal_depth = namespace["normal_depth"]
critical_depth = namespace["critical_depth"]

def write_csv(path,rows,fields=None):

    if fields is None:
        fields=list(rows[0])

    with open(
        path,"w",newline="",encoding="utf-8"
    ) as f:

        writer=csv.DictWriter(
            f,fieldnames=fields
        )

        writer.writeheader()
        writer.writerows(rows)

# -------------------------------------------------
# 1. Benchmark scenarios
# -------------------------------------------------

cases = [
    {
        "id":"B01",
        "q":108.694,
        "opening":30,
        "blockage":0,
        "n":0.035,
        "boundary":1.0
    },
    {
        "id":"B02",
        "q":108.694,
        "opening":20,
        "blockage":0,
        "n":0.035,
        "boundary":1.0
    },
    {
        "id":"B03",
        "q":108.694,
        "opening":15,
        "blockage":0,
        "n":0.035,
        "boundary":1.0
    },
    {
        "id":"B04",
        "q":108.694,
        "opening":25,
        "blockage":0,
        "n":0.035,
        "boundary":1.0
    },
    {
        "id":"B05",
        "q":108.694,
        "opening":20,
        "blockage":0.25,
        "n":0.035,
        "boundary":1.0
    },
    {
        "id":"B06",
        "q":146.911,
        "opening":20,
        "blockage":0.40,
        "n":0.035,
        "boundary":1.0
    },
    {
        "id":"B07",
        "q":75.366,
        "opening":20,
        "blockage":0,
        "n":0.035,
        "boundary":1.0
    },
    {
        "id":"B08",
        "q":108.694,
        "opening":20,
        "blockage":0,
        "n":0.025,
        "boundary":1.0
    },
    {
        "id":"B09",
        "q":108.694,
        "opening":20,
        "blockage":0,
        "n":0.045,
        "boundary":1.0
    },
    {
        "id":"B10",
        "q":108.694,
        "opening":20,
        "blockage":0,
        "n":0.035,
        "boundary":1.2
    }
]

summary=[]
geometry=[]
points=[]
reference=[]
flow_data=[]

# -------------------------------------------------
# 2. Generate equivalent cross-section geometry
# -------------------------------------------------

for case in cases:

    cid=case["id"]

    p={
        k:v
        for k,v in case.items()
        if k!="id"
    }

    p.update({
        "dx":5,
        "kc":0.3,
        "ke":0.5
    })

    result,profile=compare(**p)

    xs=namespace["stations"](5)

    downstream_depth=normal_depth(
        p["q"],30,p["n"]
    )*p["boundary"]

    flow_data.append({
        "case_id":cid,
        "discharge_m3s":p["q"],
        "downstream_boundary_type":
            "known_water_surface",
        "downstream_water_surface_relative_m":
            downstream_depth,
        "downstream_normal_depth_m":
            normal_depth(p["q"],30,p["n"]),
        "bed_slope":0.003,
        "flow_regime":"subcritical_initial_test"
    })

    for i,x in enumerate(xs):

        b=namespace["width_at"](
            x,p["opening"],p["blockage"]
        )

        z=namespace["bed"](x)

        # HEC-RAS river stations decrease downstream.
        rs=600-x

        reach_length=(
            xs[i+1]-x
            if i<len(xs)-1 else 0
        )

        geometry.append({
            "case_id":cid,
            "river":"Maraval_Synthetic",
            "reach":"Benchmark",
            "river_station":rs,
            "python_station_m":x,
            "bed_relative_m":z,
            "channel_width_m":b,
            "left_bank_station_m":0,
            "right_bank_station_m":b,
            "left_reach_length_m":reach_length,
            "channel_reach_length_m":reach_length,
            "right_reach_length_m":reach_length,
            "manning_n":p["n"],
            "contraction_coefficient":0.3,
            "expansion_coefficient":0.5
        })

        # Idealised vertical-wall rectangular section.
        # Wall height is a numerical representation,
        # not a surveyed bank elevation.

        coordinates=[
            (0,z+20),
            (0,z),
            (b,z),
            (b,z+20)
        ]

        for j,(station,elevation) in enumerate(
            coordinates,1
        ):

            points.append({
                "case_id":cid,
                "river_station":rs,
                "point_order":j,
                "cross_section_station_m":station,
                "elevation_relative_m":elevation
            })

    for row in profile:

        reference.append({
            "case_id":cid,
            "river_station":
                600-row["station_m"],
            **row
        })

    summary.append({
        "case_id":cid,
        **result,
        "effective_width_m":
            p["opening"]*(1-p["blockage"]),
        "critical_depth_m":
            critical_depth(
                p["q"],
                p["opening"]*(1-p["blockage"])
            ),
        "hecras_status":"NOT_RUN"
    })

    print(
        cid,
        "Python status:",result["status"],
        "HEC-RAS: NOT RUN"
    )

write_csv(
    OUT/"benchmark_cases.csv",
    summary
)

write_csv(
    OUT/"cross_section_metadata.csv",
    geometry
)

write_csv(
    OUT/"station_elevation_points.csv",
    points
)

write_csv(
    OUT/"steady_flow_conditions.csv",
    flow_data
)

write_csv(
    OUT/"python_reference_profiles.csv",
    reference
)

# -------------------------------------------------
# 3. HEC-RAS output template
# -------------------------------------------------

template_fields=[
    "case_id",
    "river_station",
    "water_surface_relative_m",
    "channel_velocity_ms",
    "energy_grade_relative_m",
    "channel_froude"
]

write_csv(
    OUT/"hecras_results_template.csv",
    [],
    template_fields
)

# Individual geometry packages

for case in cases:

    cid=case["id"]

    folder=OUT/"cases"/cid
    folder.mkdir(parents=True,exist_ok=True)

    write_csv(
        folder/"cross_sections.csv",
        [
            r for r in geometry
            if r["case_id"]==cid
        ]
    )

    write_csv(
        folder/"station_elevation.csv",
        [
            r for r in points
            if r["case_id"]==cid
        ]
    )

    write_csv(
        folder/"flow_conditions.csv",
        [
            r for r in flow_data
            if r["case_id"]==cid
        ]
    )

# -------------------------------------------------
# 4. Reference figures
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

fig,ax=plt.subplots(figsize=(11,6))

for cid in ["B01","B02","B03","B04"]:

    rows=[
        r for r in reference
        if r["case_id"]==cid
    ]

    if rows:

        ax.plot(
            [r["station_m"] for r in rows],
            [
                r["water_surface_relative_m"]
                for r in rows
            ],
            label=cid
        )

base=[
    r for r in reference
    if r["case_id"]=="B01"
]

ax.plot(
    [r["station_m"] for r in base],
    [r["bed_relative_m"] for r in base],
    color="black",
    linestyle="--",
    label="Hypothetical bed"
)

ax.axvspan(
    290,310,alpha=0.15,
    label="Restriction"
)

ax.set_xlabel("Downstream distance (m)")
ax.set_ylabel("Relative elevation (m)")
ax.set_title(
    "R58C: Python Reference Profiles for HEC-RAS Benchmarking"
)

ax.grid(alpha=0.25)
ax.legend()

save(fig,"R58C_01_Reference_Profiles")

fig,ax=plt.subplots(figsize=(10,5))

for cid in ["B01","B02","B03","B04"]:

    rows=[
        r for r in geometry
        if r["case_id"]==cid
    ]

    ax.step(
        [r["python_station_m"] for r in rows],
        [r["channel_width_m"] for r in rows],
        where="mid",
        label=cid
    )

ax.set_xlabel("Downstream distance (m)")
ax.set_ylabel("Channel width (m)")
ax.set_title("Synthetic Benchmark Geometry")
ax.legend()
ax.grid(alpha=0.25)

save(fig,"R58C_02_Benchmark_Geometry")

# -------------------------------------------------
# 5. Benchmark protocol
# -------------------------------------------------

lines=[
    "# R58C - Independent HEC-RAS Benchmark Preparation",
    "",
    "## Verification status",
    "",
    "Python reference simulations: GENERATED.",
    "",
    "HEC-RAS simulations: NOT RUN.",
    "",
    "Independent model agreement: NOT ESTABLISHED.",
    "",
    "## Objective",
    "",
    "Compare equivalent synthetic one-dimensional",
    "hydraulic models using consistent geometry,",
    "discharge, roughness and boundary conditions.",
    "",
    "## Benchmark scenarios",
    "",
    "| Case | Discharge | Opening | Width loss | Manning n | Python status |",
    "|---|---:|---:|---:|---:|---|"
]

for r in summary:

    lines.append(
        f"| {r['case_id']} "
        f"| {r['q']} "
        f"| {r['opening']} "
        f"| {100*r['blockage']:.0f}% "
        f"| {r['n']} "
        f"| {r['status']} |"
    )

lines.extend([
    "",
    "## HEC-RAS modelling protocol",
    "",
    "1. Create a new steady-flow project in SI units.",
    "2. Define one river and one reach.",
    "3. Enter cross-sections from the supplied geometry tables.",
    "4. Maintain river stations decreasing downstream.",
    "5. Enter the station-elevation coordinates.",
    "6. Enter reach lengths, bank stations and roughness.",
    "7. Apply contraction and expansion coefficients.",
    "8. Apply the specified discharge.",
    "9. Use the specified downstream water surface.",
    "10. Compute the subcritical steady-flow profile.",
    "11. Export water surface, velocity and energy results.",
    "12. Compare using compare_hecras.py.",
    "",
    "The CSV files are neutral geometry exchange tables.",
    "They are not native HEC-RAS project or geometry files.",
    "Manual geometry entry or a verified import workflow",
    "is required.",
    "",
    "Repeated horizontal station coordinates represent",
    "vertical walls. Confirm their treatment in HEC-RAS.",
    "Any necessary geometry adjustment must be documented.",
    "",
    "## Comparison requirements",
    "",
    "Begin with B01, the uniform-channel analytical control.",
    "Then run B02, the reference 20 m opening.",
    "",
    "Compare the same physical cross-sections.",
    "Use the same velocity and energy definitions.",
    "HEC-RAS conveyance and velocity weighting may differ",
    "from the simplified Python formulation.",
    "",
    "Retain all warnings and computational messages.",
    "Do not treat automatically substituted critical depths",
    "as equivalent converged subcritical solutions.",
    "",
    "For mixed-flow investigation, additional upstream",
    "boundary conditions and a separate documented plan",
    "are required.",
    "",
    "## Limitations",
    "",
    "The benchmark geometry is synthetic.",
    "The restriction is not a detailed bridge structure.",
    "The model has no verified site elevation datum.",
    "Cross-model agreement is not field validation.",
    "",
    "## Data",
    "",
    "- [Benchmark cases](benchmark_cases.csv)",
    "- [Cross-section metadata](cross_section_metadata.csv)",
    "- [Station elevations](station_elevation_points.csv)",
    "- [Flow conditions](steady_flow_conditions.csv)",
    "- [Python reference profiles](python_reference_profiles.csv)",
    "- [HEC-RAS results template](hecras_results_template.csv)",
    "- [Comparison program](compare_hecras.py)",
    "",
    "## Reference figures",
    "",
    "![Reference profiles](R58C_01_Reference_Profiles.png)",
    "",
    "![Benchmark geometry](R58C_02_Benchmark_Geometry.png)"
])

(OUT/"README.md").write_text(
    "\n".join(lines),
    encoding="utf-8"
)

table="".join(
    "<tr>"
    f"<td>{r['case_id']}</td>"
    f"<td>{r['q']}</td>"
    f"<td>{r['opening']}</td>"
    f"<td>{100*r['blockage']:.0f}%</td>"
    f"<td>{html.escape(r['status'])}</td>"
    "<td>Not run</td></tr>"
    for r in summary
)

page=f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport"
content="width=device-width,initial-scale=1">
<title>Maraval Bridge | R58C Benchmark</title>
<style>
body{{background:#f1f5f9;color:#183247;
font:16px system-ui,sans-serif;line-height:1.65}}
main{{max-width:1100px;margin:auto;padding:25px}}
header{{background:#12334c;color:white;padding:35px;
border-radius:12px}}
section{{background:white;padding:25px;margin:20px 0;
border-radius:12px;overflow:auto}}
img{{max-width:100%;height:auto}}
table{{width:100%;border-collapse:collapse}}
td,th{{padding:10px;border-bottom:1px solid #ddd}}
a{{color:#17618b}}
</style>
</head>
<body><main>
<header>
<p>MARAVAL WTP BRIDGE | RESEARCH PROGRAMME</p>
<h1>R58C - Independent Hydraulic Benchmark</h1>
<p>HEC-RAS model preparation and comparison protocol.</p>
</header>
<section>
<h2>Verification status</h2>
<p>Python reference results generated.</p>
<p>HEC-RAS simulations have not been executed.</p>
<p>Independent model agreement is not established.</p>
</section>
<section>
<h2>Benchmark scenarios</h2>
<table>
<tr><th>Case</th><th>Discharge</th><th>Opening</th>
<th>Width loss</th><th>Python status</th>
<th>HEC-RAS status</th></tr>
{table}
</table>
</section>
<section>
<h2>Reference profiles</h2>
<img src="R58C_01_Reference_Profiles.png"
alt="Python reference profiles">
<img src="R58C_02_Benchmark_Geometry.png"
alt="Synthetic benchmark geometry">
</section>
<section>
<h2>Model preparation and data</h2>
<p><a href="README.md">Technical protocol</a></p>
<p><a href="cross_section_metadata.csv">
Cross-section metadata</a></p>
<p><a href="station_elevation_points.csv">
Station-elevation coordinates</a></p>
<p><a href="steady_flow_conditions.csv">
Flow conditions</a></p>
<p><a href="python_reference_profiles.csv">
Python reference profiles</a></p>
<p><a href="hecras_results_template.csv">
HEC-RAS results template</a></p>
<p><a href="compare_hecras.py">
Independent comparison program</a></p>
</section>
</main></body></html>"""

(OUT/"index.html").write_text(
    page,encoding="utf-8"
)

print("")
print("R58C BENCHMARK PREPARATION COMPLETE")
print("Benchmark cases:",len(cases))
print("Cross-section records:",len(geometry))
print("Station-elevation records:",len(points))
print("Python profile records:",len(reference))
print("HEC-RAS simulations: NOT RUN")
print("Independent comparison: PENDING")
