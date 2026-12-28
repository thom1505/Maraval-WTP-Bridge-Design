"""Draw R23 cropped trial cross-sections from the R22 strand coordinates."""
import argparse
import html
import json
from pathlib import Path
from profile_clearance import (HERE, R22, DEPTH_MM, DIAMETER_MM, COVER_MM,
                               load_layout, section_polygon, screen_section)

SCALE = .48
X0 = 220
Y0 = 42
CROP_Y = 1000


def draw(config, points, rise_mm):
    polygon = section_polygon(config)
    _, _, _, values = screen_section(points, polygon, rise_mm)
    def xy(x, y):
        return X0 + SCALE*x, Y0 + SCALE*(y-CROP_Y)
    half_web = config["web_width_m"]*500
    half_bottom = config["bottom_flange_width_m"]*500
    shoulder = DEPTH_MM-config["bottom_flange_thickness_m"]*1000
    a, _ = xy(-half_web, CROP_Y)
    b, _ = xy(half_web, CROP_Y)
    l, sy = xy(-half_bottom, shoulder)
    r, by = xy(half_bottom, DEPTH_MM)
    sy = round(sy, 3)
    body = [
        '<rect width="440" height="360" fill="#f7faf8"/>',
        f'<path d="M {a} {Y0} H {b} V {sy} H {r} V {by} H {l} V {sy} H {a} Z" '
        'fill="#b8d5c8" stroke="#356d5d" stroke-width="1.5"/>',
        f'<path d="M {a} {Y0} H {b}" stroke="#356d5d" stroke-dasharray="4 3" stroke-width="2"/>',
        f'<path d="M {X0} {Y0} V {by}" stroke="#537c70" stroke-dasharray="4 4"/>'
    ]
    for _, x, y, distance, cover in values:
        px, py = xy(x, y)
        color = "#006e65" if cover >= COVER_MM-1e-7 else ("#a84638" if distance < 0 else "#9b651f")
        body.append(f'<circle cx="{px:.3f}" cy="{py:.3f}" r="{SCALE*DIAMETER_MM/2:.3f}" '
                    f'fill="{color}" stroke="#fff" stroke-width=".8"/>')
    body.append('<text x="14" y="22" fill="#294857" font-family="system-ui,sans-serif" font-size="13">'
                'Lower 600 mm of trial girder · cropped</text>')
    body.append(f'<path d="M {l} 338 H {r} M {l} 332 V 344 M {r} 332 V 344" '
                'fill="none" stroke="#587781" stroke-width="1.3"/>')
    body.append('<rect x="183" y="329" width="74" height="18" rx="4" fill="#f7faf8"/>'
                '<text x="220" y="342" text-anchor="middle" font-family="system-ui,sans-serif" '
                'font-size="13" font-weight="700" fill="#294857">750 mm</text>')
    label = html.escape(f"Trial section with {rise_mm:g} mm uniform rise")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 360" role="img" '
            f'aria-label="{label}"><title>{label}</title>'
            '<desc>Lower girder crop. Green strands meet the trial sectional cover, amber strands '
            'are inside but below the cover target, and red centres are outside the section.</desc>'
            + ''.join(body) + '</svg>')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--inputs", type=Path, default=R22 / "R10" / "trial_inputs.json")
    p.add_argument("--layout", type=Path, default=R22 / "R22" / "layout_18_coordinates.csv")
    p.add_argument("--out", type=Path, default=HERE)
    args = p.parse_args()
    config = json.loads(args.inputs.read_text(encoding="utf-8"))
    points = load_layout(args.layout, config)
    args.out.mkdir(parents=True, exist_ok=True)
    for name, rise in [("straight_section.svg", 0), ("raised_200mm_section.svg", 200)]:
        (args.out / name).write_text(draw(config, points, rise), encoding="utf-8")


if __name__ == "__main__":
    main()
