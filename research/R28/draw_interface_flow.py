"""Plot the R28 illustrative force-balance flow, including ramp jumps."""
from pathlib import Path
import interface_flow as f
HERE=Path(__file__).resolve().parent

def main():
    c,g=f.inputs(); series=[]
    for name,label,col in (("fully_bonded","Fully bonded","#176a9a"),
                           ("top0_bottom8_delay1.5","8 delayed, 1.5 m","#b25426")):
        pts=g[name]; knots=sorted({0.,f.END,*(d for d,y in pts),*(d+.6 for d,y in pts)})
        xy=[]
        for a,b in zip(knots,knots[1:]):
            if a>=f.END: break
            b=min(b,f.END)
            q0,q1,_=f.interval(c,pts,3600,.6,12.24+c["wet_slab_kN_per_m"],a,b)
            xy.extend([(a,q0),(b,q1)])
        series.append((label,col,xy))
    X=lambda x:80+680*x/f.END
    Y=lambda y:55+260*(100-y)/1800
    a=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 390" role="img" aria-labelledby="t d">',
       '<title id="t">Illustrative flange-web interface flow</title>',
       '<desc id="d">Signed elastic force-balance flow for two trial schedules under wet-deck loading.</desc>',
       '<rect width="800" height="390" fill="white"/>',
       '<g font-family="Arial,sans-serif" font-size="13" fill="#24364a">',
       '<text x="80" y="25" font-weight="bold" font-size="17">Trial interface flow at wet stage</text>']
    for y in (0,-500,-1000,-1500):
        a.extend([f'<path d="M 80 {Y(y):.2f} H 760" stroke="#dce4ec"/>',
                  f'<text x="68" y="{Y(y)+4:.2f}" text-anchor="end">{y}</text>'])
    for x in (0,.5,1,1.5,2,2.5,3):
        a.append(f'<text x="{X(x):.2f}" y="330" text-anchor="middle">{x:g}</text>')
    a.extend(['<text x="420" y="351" text-anchor="middle">Distance from end (m)</text>',
              '<text transform="translate(19 180) rotate(-90)" text-anchor="middle">Signed flow (kN/m)</text>'])
    for j,(label,col,xy) in enumerate(series):
        coords=" ".join(f"{X(x):.2f},{Y(y):.2f}" for x,y in xy)
        a.extend([f'<polyline points="{coords}" fill="none" stroke="{col}" stroke-width="2.5"/>',
                  f'<path d="M {90+j*335} 374 h 24" stroke="{col}" stroke-width="3"/>',
                  f'<text x="{120+j*335}" y="378">{label}</text>'])
    a.append('</g></svg>')
    (HERE/"interface_comparison.svg").write_text("\n".join(a),encoding="utf-8")
if __name__=="__main__": main()
