"""Draw an illustrative top-fibre transfer stress comparison for R24."""
import json
from pathlib import Path
import layout_transfer as m

HERE=Path(__file__).resolve().parent

def main():
    c=json.loads((m.R22/"R10"/"trial_inputs.json").read_text())
    base=m.baseline(m.R22/"R22"/"layout_18_coordinates.csv",c)
    name,points,shape,rise=next(v for v in m.candidates(c) if v[0]=="2x9_p40_h110-150_linear_50")
    A,ybar,I=m.section(c)
    W=24*A; force=3600.; lt=.6
    def stress(x,pts,sh,r):
        y=sum(v for u,v in pts)/len(pts)
        frac=0 if sh=="straight" else 1-2*x/m.L
        p=force*min(x/lt,1)
        return (p/A+(p*(y-r*frac-ybar)-W*x*(m.L-x)/2)*(-ybar)/I)/1000
    width,height=800,390
    left,right,top,bottom=76,766,42,312
    xs=[i*2/200 for i in range(201)]
    series=[("R22 straight","#176a9a",[stress(x,base,"straight",0) for x in xs]),
            ("Revised linear, 50 mm","#b25426",[stress(x,points,shape,rise) for x in xs])]
    ymin=min(min(s[2]) for s in series); ymax=max(max(s[2]) for s in series)
    ymin=min(-3.,int(ymin)-1); ymax=max(1.,int(ymax)+1)
    X=lambda x:left+(right-left)*x/2
    Y=lambda y:bottom-(bottom-top)*(y-ymin)/(ymax-ymin)
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
      '<title id="title">Top-fibre transfer stress near the girder end</title>',
      '<desc id="desc">Illustrative compression-positive stress comparison for two trial layouts, 3600 kN, 0.6 m transfer ramp and 12.24 kN per metre self weight.</desc>',
      '<rect width="800" height="390" fill="#fff"/>',
      '<g font-family="Arial,sans-serif" font-size="13" fill="#24364a">',
      '<text x="76" y="24" font-size="17" font-weight="bold">Top fibre at transfer</text>']
    for y in sorted(set(range(int(ymin),int(ymax)+1,2)) | {0}):
        yy=Y(y)
        parts += [f'<path d="M {left} {yy:.2f} H {right}" stroke="{ "#637688" if y==0 else "#dce4ec"}" stroke-width="{2 if y==0 else 1}"/>',
                  f'<text x="{left-12}" y="{yy+4:.2f}" text-anchor="end">{y}</text>']
    for x in (0,.5,1,1.5,2):
        xx=X(x)
        parts += [f'<text x="{xx:.2f}" y="332" text-anchor="middle">{x:g}</text>']
    parts += ['<text x="420" y="350" text-anchor="middle">Distance from end (m)</text>',
              '<text transform="translate(19 185) rotate(-90)" text-anchor="middle">Stress (MPa), compression positive</text>']
    for j,(label,col,ys) in enumerate(series):
        pts=' '.join(f'{X(x):.2f},{Y(y):.2f}' for x,y in zip(xs,ys))
        parts += [f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="2.5"/>',
                  f'<path d="M {90+j*335} 372 h 24" stroke="{col}" stroke-width="3"/>',
                  f'<text x="{120+j*335}" y="376">{label}</text>']
    parts += ['</g></svg>']
    (HERE/"transfer_stress.svg").write_text('\n'.join(parts),encoding="utf-8")

if __name__=="__main__": main()
