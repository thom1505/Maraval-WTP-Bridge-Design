"""Single-channel Manning normal-depth screening. SI units. No bridge hydraulics."""
import argparse
import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def positive(x, name):
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x) or x <= 0:
        raise ValueError(f"{name} must be a positive finite number")
    return x


def validate_section(points):
    if len(points) < 3 or any(len(p) != 2 or not all(
        isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) for v in p
    ) for p in points):
        raise ValueError("At least three finite (station_m, elevation_m) pairs are required")
    if any(b[0] <= a[0] for a, b in zip(points, points[1:])):
        raise ValueError("Stations must increase strictly; vertical segments are unsupported")
    z = [p[1] for p in points]
    i = z.index(min(z))
    j = len(z) - 1 - z[::-1].index(min(z))
    if i == 0 or j == len(z) - 1 or any(z[k+1] >= z[k] for k in range(i)) or any(
        z[k+1] <= z[k] for k in range(j, len(z)-1)
    ) or any(z[k] != z[i] for k in range(i, j+1)):
        raise ValueError("Use a single valley with strictly sloping sides and optional flat bed")
    return min(z), min(z[0], z[-1])


def geometry(points, stage):
    """Integrate clipped linear segments. Caller must validate section first."""
    area = perimeter = width = 0.0
    for (x0, z0), (x1, z1) in zip(points, points[1:]):
        d0, d1 = stage-z0, stage-z1
        if d0 <= 0 and d1 <= 0:
            continue
        fraction = 1.0 if min(d0, d1) >= 0 else max(d0, d1) / abs(d1-d0)
        dx = (x1-x0)*fraction
        area += dx * (max(d0, 0)+max(d1, 0))/2
        perimeter += math.hypot(x1-x0, z1-z0)*fraction
        width += dx
    return area, perimeter, width


def discharge(points, stage, n, slope):
    area, perimeter, _ = geometry(points, stage)
    return 0.0 if area <= 0 else area * (area/perimeter)**(2/3) * math.sqrt(slope)/n


def solve(points, q, n, slope):
    bed, limit = validate_section(points)
    positive(q, "discharge")
    positive(n, "Manning n")
    positive(slope, "energy slope")
    cap = discharge(points, limit, n, slope)
    if q > cap:
        return dict(status="exceeds_bank_limit_conveyance", stage_m=None, depth_m=None,
                    velocity_m_s=None, bank_limit_m=limit, capacity_at_limit_m3_s=cap)
    low, high = bed, limit
    for _ in range(100):
        mid = (low+high)/2
        if discharge(points, mid, n, slope) < q:
            low = mid
        else:
            high = mid
    stage = (low+high)/2
    area, perimeter, width = geometry(points, stage)
    return dict(status="uniform_flow_estimate", stage_m=stage, depth_m=stage-bed,
                velocity_m_s=q/area, bank_limit_m=limit, capacity_at_limit_m3_s=cap)


def read_input(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    for key in ("section_source", "vertical_datum", "flow_source", "roughness_source", "slope_source"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            raise ValueError(f"Document {key} before running")
    csv_path = path.parent / data["section_csv"]
    with csv_path.open(newline="", encoding="utf-8-sig") as f:
        points = [(float(r["station_m"]), float(r["elevation_m"])) for r in csv.DictReader(f)]
    return dict(inputs=data, result=solve(points, data["discharge_m3_s"], data["manning_n"], data["energy_slope"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    args = parser.parse_args()
    try:
        result = read_input(args.inputs)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, allow_nan=False))
    print("Uniform-flow screen only. Sources and engineering suitability require independent review.")


if __name__ == "__main__":
    main()
