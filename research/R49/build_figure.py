"""Plot the sampled R49 trial bending envelope, standard library only."""
import csv
from pathlib import Path

HERE=Path(__file__).resolve().parent
with (HERE/"bending_envelopes.csv").open(newline="") as f:
    rows=[r for r in csv.DictReader(f) if float(r["strip_width_m"])==1.5]
X=lambda x:80+640*(x+1.65)/3.3
Y=lambda y:310-250*(y+25)/65
svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 390" role="img">',
     '<rect width="760" height="390" fill="white"/>','<g font-family="sans-serif" fill="#17304b">',
     '<text x="380" y="27" text-anchor="middle" font-size="17">Trial transverse slab bending envelope</text>']
for y in (-25,-15,-5,0,5,15,25,35,40):
    svg.append(f'<path d="M80 {Y(y):.2f} H720" stroke="#d7e0e5"/><text x="70" y="{Y(y)+4:.2f}" text-anchor="end" font-size="11">{y}</text>')
for x in (-1.2,0,1.2):
    svg.append(f'<path d="M{X(x):.2f} 60 V310" stroke="#9baab3" stroke-dasharray="4 4"/>')
for key,color in (("upper_kNm_per_m","#007e83"),("lower_kNm_per_m","#a6522d"),("factored_dead_kNm_per_m","#68899c")):
    pts=" ".join(f'{X(float(r["station_m"])):.2f},{Y(float(r[key])):.2f}' for r in rows)
    svg.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2"/>')
for x in (-1.65,-1.2,-.6,0,.6,1.2,1.65):
    svg.append(f'<text x="{X(x):.2f}" y="328" text-anchor="middle" font-size="11">{x:g}</text>')
svg.extend(['<text x="400" y="347" text-anchor="middle" font-size="13">Transverse station (m)</text>',
    '<text x="18" y="185" transform="rotate(-90 18 185)" text-anchor="middle" font-size="13">Moment (kN·m/m)</text>',
    '<text x="380" y="373" text-anchor="middle" font-size="12">Trial strip 1.5 m · upper / lower envelope · grey = dead load</text>',
    '</g></svg>'])
(HERE/"deck_bending.svg").write_text("\n".join(svg),encoding="utf-8")
