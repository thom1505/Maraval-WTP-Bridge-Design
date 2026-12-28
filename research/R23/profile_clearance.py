"""R23 research-only sectional clearance screen for the R22 trial strands.

The R22 midspan coordinates are translated vertically without changing their
transverse positions. R20 profile shapes are used as geometric scenarios only.
No fabrication, transfer, anchorage, stress or code compliance is established.
"""
import argparse
import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
R22 = HERE.parent / "R22" / "revisions"
SPAN_M = 25.0
DEPTH_MM = 1600.0
DIAMETER_MM = 15.2
COVER_MM = 50.0
CLEAR_MM = 20.0
STATIONS = 501  # half span, inclusive, 0.025 m spacing
CASES = [("straight", 0.0)] + [
    (shape, rise) for shape in ("linear", "parabolic", "harped")
    for rise in (0.1, 0.2, 0.3)
]


def section_polygon(config, depth=DEPTH_MM):
    """Exterior of the idealised bare girder, in mm, y positive down."""
    t = 1000 * config["top_flange_thickness_m"]
    b = depth - 1000 * config["bottom_flange_thickness_m"]
    a = 500 * config["top_flange_width_m"]
    c = 500 * config["bottom_flange_width_m"]
    w = 500 * config["web_width_m"]
    if not (0 < w <= min(a, c) and 0 < t < b < depth):
        raise ValueError("Invalid I-section dimensions")
    return [(-a, 0), (a, 0), (a, t), (w, t), (w, b), (c, b),
            (c, depth), (-c, depth), (-c, b), (-w, b), (-w, t), (-a, t)]


def segment_distance(x, y, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    u = max(0.0, min(1.0, ((x-a[0])*dx + (y-a[1])*dy)/(dx*dx+dy*dy)))
    return math.hypot(x-a[0]-u*dx, y-a[1]-u*dy)


def signed_boundary_distance(x, y, polygon):
    """Positive inside, negative outside, zero at the section boundary."""
    inside = False
    distance = math.inf
    for a, b in zip(polygon, polygon[1:] + polygon[:1]):
        distance = min(distance, segment_distance(x, y, a, b))
        if (a[1] > y) != (b[1] > y):
            crossing = a[0] + (y-a[1])*(b[0]-a[0])/(b[1]-a[1])
            if x < crossing:
                inside = not inside
    if distance < 1e-9:
        return 0.0
    return distance if inside else -distance


def rise_fraction(shape, x, span=SPAN_M):
    if span <= 0 or not 0 <= x <= span:
        raise ValueError("Station outside span")
    d = min(x, span-x)
    s = max(0.0, 1.0 - 2*d/span)
    if shape == "straight":
        return 0.0
    if shape == "linear":
        return s
    if shape == "parabolic":
        return s*s
    if shape == "harped":
        return max(0.0, 1.0 - 4*d/span)
    raise ValueError("Unknown profile")


def load_layout(path, config):
    bottom_top = DEPTH_MM - 1000*config["bottom_flange_thickness_m"]
    with Path(path).open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    points = [(int(r["row"]), float(r["x_from_web_center_mm"]),
               bottom_top + float(r["y_from_flange_top_mm"])) for r in rows]
    if len(points) != 18:
        raise ValueError("R23 expects the 18-strand R22 layout")
    return points


def min_spacing(points, diameter=DIAMETER_MM):
    return min(math.hypot(a[1]-b[1], a[2]-b[2])-diameter
               for i, a in enumerate(points) for b in points[i+1:])


def screen_section(points, polygon, shift_mm, diameter=DIAMETER_MM):
    values = []
    for row, x, y in points:
        d = signed_boundary_distance(x, y-shift_mm, polygon)
        values.append((row, x, y-shift_mm, d, d-diameter/2))
    worst = min(values, key=lambda p: p[4])
    outside = sum(v[3] < -1e-7 for v in values)
    failed = sum(v[4] < COVER_MM-1e-7 for v in values)
    return worst[4], outside, failed, values


def run(config, points, stations=STATIONS):
    if stations < 2:
        raise ValueError("At least two stations required")
    polygon = section_polygon(config)
    spacing = min_spacing(points)
    summaries, samples, ends = [], [], []
    for shape, rise in CASES:
        case = f"{shape}_{rise:.1f}m"
        records = []
        for i in range(stations):
            x = SPAN_M/2 * i/(stations-1)
            shift = rise*1000*rise_fraction(shape, x)
            cover, outside, failed, values = screen_section(points, polygon, shift)
            records.append((x, cover, outside, failed))
            samples.append(dict(case=case, station_m=round(x, 6),
                                rise_mm=round(shift, 6),
                                min_signed_section_cover_mm=round(cover, 6),
                                centers_outside=outside, cover_failures=failed))
            if i == 0:
                for row, tx, ty, dist, net in values:
                    ends.append(dict(case=case, row=row, x_mm=tx,
                                     y_from_girder_top_mm=round(ty, 6),
                                     signed_center_distance_mm=round(dist, 6),
                                     signed_section_cover_mm=round(net, 6),
                                     meets_trial_cover=net >= COVER_MM-1e-7))
        worst = min(records, key=lambda r: r[1])
        passing = [r[0] for r in records if r[3] == 0]
        summaries.append(dict(case=case, shape=shape, end_rise_m=rise,
                              min_signed_section_cover_mm=round(worst[1], 6),
                              worst_station_m=round(worst[0], 6),
                              max_centers_outside=max(r[2] for r in records),
                              max_cover_failures=max(r[3] for r in records),
                              failing_half_span_samples=sum(r[3] > 0 for r in records),
                              first_passing_station_m=round(passing[0], 6) if passing else "",
                              min_clear_spacing_mm=round(spacing, 6)))
    return summaries, samples, ends


def write_csv(path, rows):
    with Path(path).open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--inputs", type=Path, default=R22 / "R10" / "trial_inputs.json")
    p.add_argument("--layout", type=Path, default=R22 / "R22" / "layout_18_coordinates.csv")
    p.add_argument("--out", type=Path, default=HERE)
    args = p.parse_args()
    config = json.loads(args.inputs.read_text(encoding="utf-8"))
    points = load_layout(args.layout, config)
    summaries, samples, ends = run(config, points)
    args.out.mkdir(parents=True, exist_ok=True)
    for filename, rows in [("profile_summary.csv", summaries),
                           ("station_samples.csv", samples), ("end_sections.csv", ends)]:
        write_csv(args.out / filename, rows)
    print(f"Wrote {len(summaries)} cases, {len(samples)} half-span samples, {len(ends)} end points")


if __name__ == "__main__":
    main()
