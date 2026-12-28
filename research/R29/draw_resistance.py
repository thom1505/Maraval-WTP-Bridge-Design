"""Draw conditional resistance sensitivity for a hypothetical interface."""
from pathlib import Path
import resistance_benchmark as r
HERE=Path(__file__).resolve().parent

def main():
    length=.9144; area=.15*length*1e6; fy=400.;fc=45.
    X=lambda x:85+670*x/4000
    Y=lambda y:310-260*y/1600
    a=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 390" role="img" aria-labelledby="t d">',
       '<title id="t">Conditional nominal resistance sensitivity</title>',
       '<desc id="d">Hypothetical nominal resistance versus assumed crossing steel density, with two force allocations.</desc>',
       '<rect width="800" height="390" fill="white"/>',
       '<g font-family="Arial,sans-serif" font-size="13" fill="#24364a">',
       '<text x="85" y="25" font-size="17" font-weight="bold">Conditional nominal resistance</text>']
    for y in (0,400,800,1200,1600):
        a.extend([f'<path d="M 85 {Y(y):.2f} H 755" stroke="#dce4ec"/>',
                  f'<text x="73" y="{Y(y)+4:.2f}" text-anchor="end">{y}</text>'])
    for x in (0,1000,2000,3000,4000):
        a.append(f'<text x="{X(x):.2f}" y="330" text-anchor="middle">{x}</text>')
    a.extend(['<text x="420" y="350" text-anchor="middle">Assumed crossing steel (mm²/m)</text>',
              '<text transform="translate(19 180) rotate(-90)" text-anchor="middle">Nominal resistance (kN)</text>'])
    for j,(pps,col,label) in enumerate(((0,"#176a9a","P = 0 kN"),(2880,"#b25426","P = 2,880 kN"))):
        pts=[]
        for density in range(0,4001,20):
            v=r.resistance(area,density*length,fy,fc,pps)["conditional_nominal_kN"]
            if v!="":pts.append(f"{X(density):.2f},{Y(v):.2f}")
        a.extend([f'<polyline points="{" ".join(pts)}" fill="none" stroke="{col}" stroke-width="3"/>',
                  f'<path d="M {90+j*335} 374 h 24" stroke="{col}" stroke-width="3"/>',
                  f'<text x="{120+j*335}" y="378">{label}</text>'])
    a.append('</g></svg>')
    (HERE/"resistance_sensitivity.svg").write_text("\n".join(a),encoding="utf-8")
if __name__=="__main__":main()
