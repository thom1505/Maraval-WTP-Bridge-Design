"""Compare R58F HEC-RAS plan HDFs with the supplied R58C reference profiles.
Requires h5py and numpy. Usage: python compare_r58f.py results.zip reference.csv output_dir
The ZIP is read in place. No HEC-RAS files are modified.
"""
import argparse, csv, io, json, math, re, zipfile
from pathlib import Path
import h5py
import numpy as np

G = 9.81
BASE = "Results/Steady/Output/Output Blocks/Base Output/Steady Profiles/Cross Sections/"

def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def metrics(values):
    a = np.asarray(values, dtype=float)
    return {"rmse": float(np.sqrt(np.mean(a*a))), "mae": float(np.mean(abs(a))),
            "bias": float(np.mean(a)), "max_absolute": float(np.max(abs(a)))}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("archive", type=Path)
    p.add_argument("reference", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with args.reference.open(encoding="utf-8-sig", newline="") as f:
        reference = {}
        for row in csv.DictReader(f):
            key = (row["case_id"], int(row["river_station"]))
            if key in reference: raise ValueError(f"Duplicate reference {key}")
            reference[key] = row
    results, summary, by_case = [], {}, {}
    with zipfile.ZipFile(args.archive) as z:
        names = {n.replace("\\", "/"): n for n in z.namelist()}
        for case in ("B01", "B02"):
            def file_with(suffix):
                matches = [orig for norm, orig in names.items()
                           if norm.startswith(case + "/") and norm.lower().endswith(suffix)]
                if len(matches) != 1: raise ValueError(f"{case}: expected one {suffix}, got {len(matches)}")
                return z.read(matches[0])
            plan = file_with(".p01").decode("utf-8-sig", errors="replace")
            if not re.search(r"(?m)^Subcritical Flow\s*$", plan):
                raise ValueError(f"{case}: plan is not explicitly subcritical")
            with h5py.File(io.BytesIO(file_with(".p01.hdf")), "r") as f:
                units = f.attrs.get("Units System", b"")
                if b"SI Units" not in bytes(units): raise ValueError(f"{case}: expected SI units")
                attrs = f["Results/Steady/Output/Geometry Info/Cross Section Attributes"][:]
                stations = [int(r["Station"]) for r in attrs]
                if stations != list(range(600, -1, -5)): raise ValueError(f"{case}: unexpected station ordering")
                def data(name):
                    a = np.asarray(f[BASE+name][:], dtype=float)
                    if a.shape != (1, 121) or not np.all(np.isfinite(a)):
                        raise ValueError(f"{case}: invalid {name}")
                    return a[0]
                ws, eg, q = data("Water Surface"), data("Energy Grade"), data("Flow")
                vel = data("Additional Variables/Velocity Channel")
                depth = data("Additional Variables/Hydraulic Depth Channel")
                if np.any(depth <= 0): raise ValueError("Nonpositive hydraulic depth")
                froude = vel / np.sqrt(G * depth)
                geom = f["Geometry/Cross Sections"]
                info = geom["Station Elevation Info"][:]
                points = geom["Station Elevation Values"][:]
                ninfo = geom["Manning's n Info"][:]
                nvals = geom["Manning's n Values"][:]
                geomattrs = geom["Attributes"][:]
                geometry_max_error = 0.0
                case_rows = []
                for i, rs in enumerate(stations):
                    r = reference[(case, rs)]
                    b, bed = float(r["width_m"]), float(r["bed_relative_m"])
                    off, count = info[i]
                    xy = points[off:off+count].astype(float)
                    expected = np.array([[0,bed+20],[0,bed],[b,bed],[b,bed+20]])
                    if xy.shape != expected.shape: raise ValueError(f"{case}/{rs}: unexpected geometry")
                    geometry_max_error = max(geometry_max_error, float(np.max(abs(xy-expected))))
                    no, nc = ninfo[i]
                    if nc != 3 or not np.allclose(nvals[no:no+nc,1], .035, atol=1e-6):
                        raise ValueError(f"{case}/{rs}: unexpected roughness")
                    if not np.allclose([geomattrs[i]["Left Bank"], geomattrs[i]["Right Bank"]], [0,b], atol=1e-5):
                        raise ValueError(f"{case}/{rs}: unexpected bank stations")
                    if not np.allclose([geomattrs[i]["Contr"],geomattrs[i]["Expan"]], [.3,.5], atol=1e-6):
                        raise ValueError(f"{case}/{rs}: unexpected loss coefficients")
                    row = {"case_id":case, "river_station":rs, "distance_from_upstream_m":600-rs,
                           "width_m":b, "bed_relative_m":bed, "hecras_flow_m3s":q[i],
                           "python_ws_m":float(r["water_surface_relative_m"]), "hecras_ws_m":ws[i],
                           "python_eg_m":float(r["energy_grade_relative_m"]), "hecras_eg_m":eg[i],
                           "python_velocity_ms":float(r["velocity_ms"]), "hecras_velocity_ms":vel[i],
                           "python_froude":float(r["froude"]), "hecras_froude_derived":froude[i]}
                    for var, left, right in [("ws_m","hecras_ws_m","python_ws_m"),
                        ("eg_m","hecras_eg_m","python_eg_m"),
                        ("velocity_ms","hecras_velocity_ms","python_velocity_ms"),
                        ("froude","hecras_froude_derived","python_froude")]:
                        row["delta_"+var] = row[left]-row[right]
                    case_rows.append(row)
                msg = bytes(f["Results/Summary/Compute Messages (text)"][0]).decode(errors="replace")
                summary[case] = {"sections":len(case_rows), "regime":"Subcritical",
                    "finished_message": "Finished Steady Flow Simulation" in msg,
                    "geometry_max_absolute_difference":geometry_max_error,
                    "flow_range_m3s":[float(q.min()),float(q.max())],
                    "max_derived_froude":float(froude.max()),
                    "metrics":{v:metrics([r["delta_"+v] for r in case_rows])
                               for v in ("ws_m","eg_m","velocity_ms","froude")}}
                worst = max(case_rows, key=lambda r:abs(r["delta_ws_m"]))
                summary[case]["worst_ws_station"] = worst["river_station"]
                summary[case]["worst_ws_signed_m"] = worst["delta_ws_m"]
                results.extend(case_rows)
                by_case[case] = {r["river_station"]:r for r in case_rows}
    afflux = []
    for rs in sorted(by_case["B01"], reverse=True):
        a,b = by_case["B01"][rs],by_case["B02"][rs]
        py = b["python_ws_m"]-a["python_ws_m"]
        hec = b["hecras_ws_m"]-a["hecras_ws_m"]
        afflux.append({"river_station":rs,"distance_from_upstream_m":600-rs,
                       "python_afflux_m":py,"hecras_afflux_m":hec,"difference_m":hec-py})
    summary["afflux_at_rs320"] = next(r for r in afflux if r["river_station"]==320)
    summary["peak_upstream_afflux"] = {
        model: max((r for r in afflux if r["river_station"]>310),
                   key=lambda r:r[model+"_afflux_m"])
        for model in ("python","hecras")}
    summary["afflux_metrics"] = metrics([r["difference_m"] for r in afflux])
    write_csv(args.output/"section_comparison.csv", results)
    write_csv(args.output/"afflux_comparison.csv", afflux)
    (args.output/"metrics.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary,indent=2))

if __name__ == "__main__": main()
