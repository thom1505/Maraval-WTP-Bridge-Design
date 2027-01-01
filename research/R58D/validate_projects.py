"""Static checks for R58D draft inputs. Does not run or validate HEC-RAS."""
import argparse
import csv
import math
import re
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "R58C"


def table(name):
    with (DATA / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def fields(line):
    return [float(line[i:i+8]) for i in range(0, len(line), 8)]


def close(a, b):
    return math.isfinite(a) and abs(a-b) <= 0.00051


def check(root, case, metadata, flows):
    base = root / case / ("Maraval_" + case)
    prj = base.with_suffix(".prj").read_text(encoding="ascii")
    geom = base.with_suffix(".g01").read_text(encoding="ascii")
    flow = base.with_suffix(".f01").read_text(encoding="ascii")
    for token in ("SI Units=1", "Geom File=g01", "Flow File=f01"):
        if token not in prj:
            raise ValueError(f"{case}: missing {token}")
    blocks = re.split(r"(?m)^Type RM Length L Ch R = ", geom)[1:]
    expected = {float(r["river_station"]): r for r in metadata if r["case_id"] == case}
    seen = set()
    for block in blocks:
        lines = block.splitlines()
        rs = float(lines[0].split(",")[1])
        if rs not in expected or rs in seen:
            raise ValueError(f"{case}: unexpected or duplicate station {rs}")
        seen.add(rs)
        row = expected[rs]
        idx = next(i for i, line in enumerate(lines) if line.startswith("#Sta/Elev="))
        if int(lines[idx].split("=")[1]) != 4 or len(fields(lines[idx+1])) != 8:
            raise ValueError(f"{case}/{rs}: invalid station-elevation block")
        idx = next(i for i, line in enumerate(lines) if line.startswith("#Mann="))
        mann = fields(lines[idx+1])
        if len(mann) != 9:
            raise ValueError(f"{case}/{rs}: expected three Manning triplets")
        targets = [0, float(row["left_bank_station_m"]), float(row["right_bank_station_m"])]
        for j, station in enumerate(targets):
            if not (close(mann[3*j], station) and close(mann[3*j+1], float(row["manning_n"]))
                    and close(mann[3*j+2], 0)):
                raise ValueError(f"{case}/{rs}: Manning record {j+1} mismatch")
        bank = next(line for line in lines if line.startswith("Bank Sta="))
        banks = [float(x) for x in bank.split("=")[1].split(",")]
        if len(banks) != 2 or not all(close(a,b) for a,b in zip(banks, targets[1:])):
            raise ValueError(f"{case}/{rs}: bank mismatch")
    if len(seen) != 121 or seen != set(expected):
        raise ValueError(f"{case}: incomplete sections")
    f = next(r for r in flows if r["case_id"] == case)
    ws = re.search(r"(?m)^Dn Known WS=\s*([-\d.]+)", flow)
    if "Dn Type= 1" not in flow or not ws or not close(float(ws.group(1)), float(f["downstream_water_surface_relative_m"])):
        raise ValueError(f"{case}: downstream boundary mismatch")
    print(f"{case}: static input checks passed ({len(seen)} sections)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--cases", nargs="+", default=["B01", "B02"])
    args = parser.parse_args()
    metadata, flows = table("cross_section_metadata.csv"), table("steady_flow_conditions.csv")
    for case in args.cases:
        check(args.root, case, metadata, flows)
    print("HEC-RAS native loading and computation remain unverified.")
