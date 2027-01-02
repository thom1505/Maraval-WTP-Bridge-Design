"""Local and cumulative steady energy diagnostics for the R61 native snapshot."""
import argparse
import csv
import math
from collections import defaultdict
from pathlib import Path

G = 9.81
REQUIRED = ("river_station", "hec_ws_m", "energy_m", "velocity_ms",
            "alpha", "sf", "flow_m3s", "conveyance")


def load(path):
    groups = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            values = {k: float(row[k]) for k in REQUIRED}
            if not all(math.isfinite(v) for v in values.values()):
                raise ValueError("Nonfinite section value")
            if values["sf"] < 0 or values["conveyance"] <= 0:
                raise ValueError("Invalid friction slope or conveyance")
            groups[row["case_id"]].append(values)
    if not groups:
        raise ValueError("Empty snapshot")
    return groups


def friction(a, b, method):
    s, t = a["sf"], b["sf"]
    if method == "arithmetic":
        return (s + t) / 2
    if method == "geometric":
        return math.sqrt(s * t)
    if method == "harmonic":
        return 2 * s * t / (s + t) if s + t else 0.0
    if method == "average_conveyance":
        return ((a["flow_m3s"] + b["flow_m3s"]) /
                (a["conveyance"] + b["conveyance"])) ** 2
    raise ValueError(method)


def audit(groups):
    edges, summaries = [], []
    for case, sections in sorted(groups.items()):
        sections = sorted(sections, key=lambda s: -s["river_station"])
        if len(sections) < 2:
            raise ValueError("At least two sections per case required")
        for method in ("arithmetic", "geometric", "harmonic", "average_conveyance"):
            residuals = []
            cumulative = 0.0
            for a, b in zip(sections, sections[1:]):
                length = a["river_station"] - b["river_station"]
                if length <= 0:
                    raise ValueError("Duplicate or invalid river station")
                if not math.isclose(a["flow_m3s"], b["flow_m3s"], rel_tol=1e-6):
                    raise ValueError("Lateral flow is not supported")
                va = a["alpha"] * a["velocity_ms"] ** 2 / (2 * G)
                vb = b["alpha"] * b["velocity_ms"] ** 2 / (2 * G)
                dv = vb - va
                coefficient = 0.3 if dv > 0 else 0.5
                transition = coefficient * abs(dv)
                hf = length * friction(a, b, method)
                drop = a["energy_m"] - b["energy_m"]
                residual = drop - hf - transition
                cumulative += residual
                residuals.append(residual)
                edges.append(dict(case_id=case, method=method,
                    upstream_rs=a["river_station"], downstream_rs=b["river_station"],
                    length_proxy_m=length, energy_drop_m=drop,
                    velocity_head_change_m=dv, transition_m=transition,
                    friction_m=hf, residual_m=residual,
                    cumulative_residual_m=cumulative))
            worst = max(range(len(residuals)), key=lambda i: abs(residuals[i]))
            summaries.append(dict(case_id=case, method=method, edges=len(residuals),
                mean_absolute_residual_m=sum(map(abs, residuals))/len(residuals),
                max_absolute_residual_m=abs(residuals[worst]),
                worst_upstream_rs=sections[worst]["river_station"],
                signed_closure_m=cumulative,
                absolute_residual_sum_m=sum(map(abs, residuals))))
    return edges, summaries


def write(path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    edges, summaries = audit(load(args.input))
    args.output.mkdir(parents=True, exist_ok=False)
    write(args.output / "edges.csv", edges)
    write(args.output / "summary.csv", summaries)
    for row in summaries:
        print(row)
