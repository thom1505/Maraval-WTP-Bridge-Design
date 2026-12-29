"""Create a comparison of historical trial midspan ratios."""
import csv
from pathlib import Path

HERE=Path(__file__).resolve().parent


def read(name):
    with name.open(newline="") as f:
        return list(csv.DictReader(f))


rows=read(HERE/"transverse_results.csv")
baseline={float(r["span_m"]):float(r["Mu_over_phi_Mn"])
          for r in read(HERE.parent/"R41"/"lrfd_trial_checks.csv")
          if float(r["assumed_live_share"])==.45}
svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 420" role="img">',
     '<rect width="760" height="420" fill="white"/>',
     '<g font-family="sans-serif" fill="#17304b">',
     '<text x="380" y="28" text-anchor="middle" font-size="17">Trial midspan moment ratio</text>']
x0,y0,height=76,327,250
Y=lambda r:y0-height*r/1.2
for v in (0,.3,.6,.9,1.2):
    svg.append(f'<path d="M{x0} {Y(v):.1f} H720" stroke="#d7e0e5"/><text x="65" y="{Y(v)+4:.1f}" text-anchor="end" font-size="12">{v:.1f}</text>')
svg.append(f'<path d="M{x0} {Y(1):.1f} H720" stroke="#a6522d" stroke-dasharray="5 4"/><text x="718" y="{Y(1)-5:.1f}" text-anchor="end" font-size="11" fill="#a6522d">Ratio 1.0</text>')
for i,span in enumerate((15.,20.,25.)):
    group=[r for r in rows if float(r["span_m"])==span]
    edge=float(group[0]["illustrative_ratio"])
    center=float(group[1]["illustrative_ratio"])
    for j,(v,color) in enumerate(((baseline[span],"#68899c"),(edge,"#007e83"),(center,"#b67e45"))):
        x=130+i*208+j*44
        svg.append(f'<rect x="{x}" y="{Y(v):.1f}" width="36" height="{y0-Y(v):.1f}" fill="{color}" rx="2"/><text x="{x+18}" y="{Y(v)-5:.1f}" font-size="11" text-anchor="middle">{v:.2f}</text>')
    svg.append(f'<text x="{196+i*208}" y="348" text-anchor="middle" font-size="14">{span:g} m</text>')
for x,c,t in ((95,"#68899c","R41 · 45% share"),(285,"#007e83","R48 · edge bound"),(505,"#b67e45","R48 · centre bound")):
    svg.append(f'<rect x="{x}" y="370" width="14" height="12" fill="{c}"/><text x="{x+20}" y="381" font-size="12">{t}</text>')
svg.append('<text x="380" y="407" font-size="11" text-anchor="middle">Conditional comparison using trial loads and historical resistance</text></g></svg>')
(HERE/"transverse_comparison.svg").write_text("\n".join(svg),encoding="utf-8")
