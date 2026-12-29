"""Plot a profile CSV. A plot does not validate the underlying model."""
import argparse
import csv
from pathlib import Path


def draw(source, target, title):
    with open(source,newline="",encoding="utf-8") as f:
        rows=list(csv.DictReader(f))
    if len(rows)<2:
        raise ValueError("At least two profile rows required")
    from html import escape
    xs=[float(r["chainage_m"]) for r in rows]
    bed=[float(r["min_bed_m"]) for r in rows]
    water=[float(r["water_surface_m"]) for r in rows]
    xmin,xmax=min(xs),max(xs)
    ymin,ymax=min(bed),max(water)
    if xmax<=xmin or ymax<=ymin:
        raise ValueError("Invalid plot range")
    pad=(ymax-ymin)*.12
    ymin-=pad
    ymax+=pad
    X=lambda x:80+620*(x-xmin)/(xmax-xmin)
    Y=lambda y:310-240*(y-ymin)/(ymax-ymin)
    parts=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 380" role="img">',
           '<rect width="760" height="380" fill="#fff"/>',
           f'<text x="380" y="28" text-anchor="middle" font-family="sans-serif" font-size="17" fill="#17304b">{escape(title)}</text>']
    for i in range(6):
        y=ymin+(ymax-ymin)*i/5
        parts.append(f'<path d="M80 {Y(y):.2f} H700" stroke="#d7e0e5"/><text x="70" y="{Y(y)+4:.2f}" text-anchor="end" font-size="11" font-family="sans-serif">{y:.2f}</text>')
    for i in range(5):
        x=xmin+(xmax-xmin)*i/4
        parts.append(f'<text x="{X(x):.2f}" y="328" text-anchor="middle" font-size="11" font-family="sans-serif">{x:g}</text>')
    for values,color in [(bed,"#a6522d"),(water,"#007e83")]:
        points=" ".join(f"{X(x):.2f},{Y(y):.2f}" for x,y in zip(xs,values))
        parts.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="3"/>')
    parts.extend(['<text x="390" y="350" text-anchor="middle" font-family="sans-serif" font-size="13">Downstream chainage (m)</text>',
                  '<text x="18" y="190" transform="rotate(-90 18 190)" text-anchor="middle" font-family="sans-serif" font-size="13">Elevation (m)</text>',
                  '<text x="110" y="58" fill="#007e83" font-family="sans-serif" font-size="12">Water surface</text>',
                  '<text x="255" y="58" fill="#a6522d" font-family="sans-serif" font-size="12">Minimum bed</text>','</svg>'])
    Path(target).write_text("\n".join(parts),encoding="utf-8")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("source")
    p.add_argument("target")
    p.add_argument("--title",required=True)
    a=p.parse_args()
    draw(a.source,a.target,a.title)
