"""Build draft HEC-RAS 1D steady projects from the R58C exchange tables.
HEC-RAS must open, check and compute each project before it is evidence.
"""
import argparse
import csv
import math
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "R58C"


def read(name):
    with (DATA / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def number(value):
    value = float(value)
    if not math.isfinite(value):
        raise ValueError("Non-finite input")
    return value


def fixed(values, width=8):
    fields = [f"{v:{width}.3f}" for v in values]
    if any(len(v) > width for v in fields):
        raise ValueError("Value exceeds fixed-width field")
    return "".join(fields)


def build(case, out, metadata, points, flows):
    rows = sorted(metadata[case], key=lambda r: -number(r["river_station"]))
    flow = flows[case]
    if len(rows) != 121:
        raise ValueError(f"{case}: expected 121 sections")
    stations = [number(r["river_station"]) for r in rows]
    if stations != list(range(600, -1, -5)):
        raise ValueError(f"{case}: unexpected station spacing")
    folder = out / case
    folder.mkdir(parents=True, exist_ok=False)
    name = "Maraval_" + case
    river, reach = "Maraval_Synth", rows[0]["reach"]
    if any(r["river"] != rows[0]["river"] or r["reach"] != reach for r in rows):
        raise ValueError("Multiple reaches are not supported")

    prj = (f"Proj Title=Maraval {case} draft\nCurrent Plan=\n"
           "Default Exp/Contr=0.5,0.3\nSI Units=1\nEnglish Units=0\n"
           "Geom File=g01\nGeom Title=R58C geometry\n"
           "Flow File=f01\nFlow Title=R58C steady flow\n")
    geom = ["Geom Title=R58C geometry", "Program Version=7.00",
            f"River Reach={river},{reach}", "Reach XY= 2",
            f"{-5:16.3f}{0:16.3f}{605:16.3f}{0:16.3f}"]
    for r, rs in zip(rows, stations):
        s = str(int(rs))
        xyz = sorted(points[(case, s)], key=lambda p: int(p["point_order"]))
        if len(xyz) != 4:
            raise ValueError(f"Unexpected point count at {case}/{s}")
        vals = [v for p in xyz for v in
                (number(p["cross_section_station_m"]),
                 number(p["elevation_relative_m"]))]
        b = number(r["channel_width_m"])
        n = number(r["manning_n"])
        lengths = [number(r[k]) for k in
                   ("left_reach_length_m", "channel_reach_length_m",
                    "right_reach_length_m")]
        if b <= 0 or n <= 0:
            raise ValueError("Invalid width or roughness")
        geom.extend([
            f"Type RM Length L Ch R = 1 ,{s},{lengths[0]:g},{lengths[1]:g},{lengths[2]:g}",
            "XS GIS Cut Line= 2",
            f"{600-rs:16.3f}{b/2:16.3f}{600-rs:16.3f}{-b/2:16.3f}",
            f"#Sta/Elev= {len(xyz)}", fixed(vals),
            "#Mann= 3 , 0 , 0",
            fixed([0, n, 0, number(r["left_bank_station_m"]), n, 0,
                   number(r["right_bank_station_m"]), n, 0]),
            f"Bank Sta={number(r['left_bank_station_m']):g},{number(r['right_bank_station_m']):g}",
            f"Exp/Cntr={number(r['expansion_coefficient']):g},{number(r['contraction_coefficient']):g}"
        ])
    q = number(flow["discharge_m3s"])
    ws = number(flow["downstream_water_surface_relative_m"])
    if flow["downstream_boundary_type"] != "known_water_surface":
        raise ValueError("Unsupported boundary")
    steady = ["Flow Title=R58C steady flow", "Program Version=7.00",
              "Number of Profiles= 1", f"Profile Names={case}",
              f"River Rch & RM={river},{reach},600", fixed([q]),
              f"Boundary for River Rch & Prof#={river},{reach}, 1",
              "Up Type= 0", "Dn Type= 1", f"Dn Known WS= {ws:.6f}"]
    for suffix, content in (("prj", prj), ("g01", "\n".join(geom)+"\n"),
                            ("f01", "\n".join(steady)+"\n")):
        (folder / f"{name}.{suffix}").write_text(content, encoding="ascii")
    return folder / f"{name}.prj"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--cases", nargs="+", default=["B01", "B02"],
                    choices=[f"B{i:02}" for i in range(1, 11)])
    args = ap.parse_args()
    if len(set(args.cases)) != len(args.cases):
        ap.error("Duplicate cases")
    for case in args.cases:
        if (args.out / case).exists():
            ap.error(f"Output exists for {case}; choose a new output folder")
    metadata, points = defaultdict(list), defaultdict(list)
    for r in read("cross_section_metadata.csv"):
        metadata[r["case_id"]].append(r)
    for r in read("station_elevation_points.csv"):
        points[(r["case_id"], r["river_station"])].append(r)
    flows = {r["case_id"]: r for r in read("steady_flow_conditions.csv")}
    for case in args.cases:
        print("Draft project:", build(case, args.out, metadata, points, flows))
    print("Open each project in HEC-RAS, inspect geometry and flow, then create and compute a steady plan.")
    print("No HEC-RAS computation has been performed by this script.")


if __name__ == "__main__":
    main()
