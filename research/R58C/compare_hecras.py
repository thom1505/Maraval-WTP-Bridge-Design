import csv
import math
import sys
from pathlib import Path
from collections import defaultdict

OUT=Path(__file__).resolve().parent

reference_file=OUT/"python_reference_profiles.csv"

ras_file=(
    Path(sys.argv[1])
    if len(sys.argv)>1
    else OUT/"hecras_results.csv"
)

if not ras_file.exists():

    raise SystemExit(
        "HEC-RAS results not supplied. "
        "Run HEC-RAS and export actual results first."
    )

def read(path):

    with open(
        path,encoding="utf-8-sig"
    ) as f:

        return list(csv.DictReader(f))

reference=read(reference_file)
ras=read(ras_file)

if not ras:

    raise SystemExit(
        "HEC-RAS results file is empty."
    )

def key(row):

    return (
        row["case_id"],
        round(float(row["river_station"]),6)
    )

ref_index={
    key(r):r
    for r in reference
}

seen=set()
comparisons=[]
unmatched=[]

for r in ras:

    k=key(r)

    if k in seen:

        raise ValueError(
            f"Duplicate HEC-RAS result: {k}"
        )

    seen.add(k)

    if k not in ref_index:

        unmatched.append(k)
        continue

    p=ref_index[k]

    py_ws=float(
        p["water_surface_relative_m"]
    )

    ras_ws=float(
        r["water_surface_relative_m"]
    )

    if not (
        math.isfinite(py_ws)
        and math.isfinite(ras_ws)
    ):

        raise ValueError(
            f"Invalid water surface at {k}"
        )

    result={
        "case_id":k[0],
        "river_station":k[1],
        "python_water_surface_m":py_ws,
        "hecras_water_surface_m":ras_ws,
        "water_surface_error_m":ras_ws-py_ws
    }

    pairs=[
        (
            "velocity_ms",
            "channel_velocity_ms",
            "velocity_error_ms"
        ),
        (
            "energy_grade_relative_m",
            "energy_grade_relative_m",
            "energy_error_m"
        ),
        (
            "froude",
            "channel_froude",
            "froude_error"
        )
    ]

    for a,b,label in pairs:

        value=r.get(b,"").strip()

        if value:

            measured=float(value)

            if not math.isfinite(measured):

                raise ValueError(
                    f"Invalid value at {k}: {b}"
                )

            result[label]=(
                measured-float(p[a])
            )

        else:

            result[label]=""

    comparisons.append(result)

if not comparisons:

    raise SystemExit(
        "No matching reference cross-sections."
    )

groups=defaultdict(list)

for r in comparisons:

    groups[r["case_id"]].append(r)

metrics=[]

for cid,rows in groups.items():

    expected=sum(
        r["case_id"]==cid
        for r in reference
    )

    for variable in [
        "water_surface_error_m",
        "velocity_error_ms",
        "energy_error_m",
        "froude_error"
    ]:

        errors=[
            float(r[variable])
            for r in rows
            if r[variable]!=""
        ]

        if not errors:
            continue

        metrics.append({
            "case_id":cid,
            "variable":variable,
            "matched_values":len(errors),
            "expected_sections":expected,
            "coverage_pct":
                100*len(errors)/expected,
            "rmse":math.sqrt(
                sum(e*e for e in errors)
                /len(errors)
            ),
            "mae":
                sum(abs(e) for e in errors)
                /len(errors),
            "bias":
                sum(errors)/len(errors),
            "maximum_absolute_error":
                max(abs(e) for e in errors)
        })

def write(name,rows):

    with open(
        OUT/name,"w",
        newline="",encoding="utf-8"
    ) as f:

        writer=csv.DictWriter(
            f,fieldnames=list(rows[0])
        )

        writer.writeheader()
        writer.writerows(rows)

write(
    "hecras_section_comparison.csv",
    comparisons
)

write(
    "hecras_comparison_metrics.csv",
    metrics
)

# Compare afflux at the fixed station, where
# both unrestricted and restricted results exist.

index={
    (
        r["case_id"],
        r["river_station"]
    ):r
    for r in comparisons
}

afflux=[]

# Python station 280 m = river station 320 m.

for cid in ["B02","B03","B04","B05"]:

    baseline=index.get(("B01",320.0))
    restricted=index.get((cid,320.0))

    if baseline is None or restricted is None:
        continue

    py_afflux=(
        restricted["python_water_surface_m"]
        -baseline["python_water_surface_m"]
    )

    ras_afflux=(
        restricted["hecras_water_surface_m"]
        -baseline["hecras_water_surface_m"]
    )

    afflux.append({
        "case_id":cid,
        "river_station":320,
        "python_afflux_m":py_afflux,
        "hecras_afflux_m":ras_afflux,
        "afflux_difference_m":
            ras_afflux-py_afflux
    })

if afflux:

    write(
        "hecras_afflux_comparison.csv",
        afflux
    )

print("Matched cross-sections:",len(comparisons))
print("Unmatched HEC-RAS rows:",len(unmatched))

for r in metrics:

    print(
        r["case_id"],
        r["variable"],
        "RMSE:",round(r["rmse"],6),
        "MAE:",round(r["mae"],6),
        "Bias:",round(r["bias"],6),
        "Coverage:",round(r["coverage_pct"],2)
    )

print("Comparison completed for supplied results.")
print("Review model warnings and geometry equivalence.")
print("Cross-model agreement is not field validation.")
