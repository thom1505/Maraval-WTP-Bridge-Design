"""Draw a research-only comparison using the R25 trial assumptions."""
import json
from pathlib import Path
import debond_screen as s
HERE=Path(__file__).resolve().parent

def main():
    c=json.loads((s.m.R22/"R10"/"trial_inputs.json").read_text())
    pts=s.m.baseline(s.m.R22/"R22"/"layout_18_coordinates.csv",c)
    schedules=dict(s.schedules(pts))
    A,bar,I=s.m.section(c)
    series=[]
    for name,label,color in (("fully_bonded","Fully bonded","#176a9a"),
                              ("top0_bottom8_delay1.5","8 delayed, 1.5 m","#b25426")):
        vals=[]
        for i in range(301):
            x=i/100
            p,py=s.state(x,pts,schedules[name],3600,.6)
            v=(p/A+(py-p*bar-12.24*x*(s.m.L-x)/2)*(-bar)/I)/1000
            vals.append((x,v))
        series.append((label,color,vals))
    ymin=min(-3,min(y for _,_,v in series for x,y in v)-.3)
    ymax=max(1,max(y for _,_,v in series for x,y in v)+.3)
    X=lambda x:75+690*x/3
    Y=lambda y:310-260*(y-ymin)/(ymax-ymin)
    a=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 390" role="img" aria-labelledby="t d">',
       '<title id="t">Trial top-fibre transfer stresses</title>',
       '<desc id="d">Compression-positive elastic stress over the first three metres for fully bonded and selectively delayed trial strands.</desc>',
       '<rect width="800" height="390" fill="white"/>',
       '<g font-family="Arial,sans-serif" font-size="13" fill="#24364a">',
       '<text x="75" y="25" font-weight="bold" font-size="17">Top fibre at transfer</text>']
    for y in (-3,-2,-1,0,1):
        if ymin<=y<=ymax:
            yy=Y(y)
            a.extend([f'<path d="M 75 {yy:.2f} H 765" stroke="{ "#637688" if y==0 else "#dce4ec" }" stroke-width="{2 if y==0 else 1}"/>',
                      f'<text x="62" y="{yy+4:.2f}" text-anchor="end">{y}</text>'])
    for x in (0,.5,1,1.5,2,2.5,3):
        a.append(f'<text x="{X(x):.2f}" y="330" text-anchor="middle">{x:g}</text>')
    a.extend(['<text x="420" y="351" text-anchor="middle">Distance from end (m)</text>',
              '<text transform="translate(19 180) rotate(-90)" text-anchor="middle">Stress (MPa), compression positive</text>'])
    for j,(label,col,vals) in enumerate(series):
        ptsstr=' '.join(f'{X(x):.2f},{Y(y):.2f}' for x,y in vals)
        a.extend([f'<polyline points="{ptsstr}" fill="none" stroke="{col}" stroke-width="2.5"/>',
                  f'<path d="M {90+j*335} 374 h 24" stroke="{col}" stroke-width="3"/>',
                  f'<text x="{120+j*335}" y="378">{label}</text>'])
    a.append('</g></svg>')
    (HERE/"transfer_comparison.svg").write_text('\n'.join(a),encoding="utf-8")

if __name__=="__main__": main()
