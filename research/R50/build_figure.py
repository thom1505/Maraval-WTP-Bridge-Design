"""Draw a sensitivity chart from the generated R50 CSV."""
import csv
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
with (HERE/"crack_sensitivity.csv").open(newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
W, H = 900, 490
left, right, top, bottom = 85, 850, 78, 385
def x(v): return left + (v-100)/200*(right-left)
def y(v): return bottom-v/350*(bottom-top)
parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc">',
         '<title id="title">Trial cracked steel stress sensitivity</title>',
         '<desc id="desc">Bottom-face stress for two trial strip widths and historical stress reference versus bar spacing.</desc>',
         '<rect width="900" height="490" rx="14" fill="#fff"/>',
         '<g font-family="Arial,sans-serif" fill="#17304b">',
         '<text x="85" y="32" font-size="22" font-weight="bold">Trial bottom-face steel stress</text>',
         '<text x="85" y="55" font-size="14">Cracked elastic model · 16 mm bars · 50 mm cover</text>']
for v in range(0, 351, 50):
    parts += [f'<path d="M{left} {y(v):.2f} H{right}" stroke="#dbe4ea"/>',
              f'<text x="72" y="{y(v)+5:.2f}" text-anchor="end" font-size="13">{v}</text>']
for v in range(100, 301, 50):
    parts += [f'<text x="{x(v):.2f}" y="407" text-anchor="middle" font-size="13">{v}</text>']
for width, field, color, dash in [(1., "steel_MPa", "#b34f22", ""),
        (1.5, "steel_MPa", "#087e83", ""), (1., "historical_reference_MPa", "#52667b", ' stroke-dasharray="7 5"')]:
    group = [r for r in rows if float(r["strip_width_m"])==width and r["tension_face"]=="bottom"]
    pts = " ".join(f'{x(float(r["spacing_mm"])):.2f},{y(float(r[field])):.2f}' for r in group)
    parts.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="3"{dash}/>')
parts += ['<text x="465" y="431" text-anchor="middle" font-size="14">Trial bar spacing (mm)</text>',
          '<text x="22" y="235" text-anchor="middle" transform="rotate(-90 22 235)" font-size="14">Stress (MPa)</text>',
          '<text x="85" y="464" fill="#b34f22" font-size="14">━ 1.0 m strip</text>',
          '<text x="300" y="464" fill="#087e83" font-size="14">━ 1.5 m strip</text>',
          '<text x="520" y="464" fill="#52667b" font-size="14">┄ Historical reference</text>', '</g></svg>']
(HERE/"service_stress.svg").write_text("\n".join(parts), encoding="utf-8")
