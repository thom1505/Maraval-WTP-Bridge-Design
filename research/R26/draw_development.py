"""Draw the conditional full-development length counts for one R26 scenario."""
import development_benchmark as d
from pathlib import Path
HERE=Path(__file__).resolve().parent

def main():
    groups=d.schedules(HERE.parent/"R25"/"strand_schedule.csv")
    fpe=.8*3600*1000/(d.N*d.AREA_MM2)
    series=[]
    for name,label,color in (("fully_bonded","Fully bonded","#176a9a"),
                              ("top0_bottom8_delay1.5","8 delayed 1.5 m","#b25426")):
        thresholds=[(delay+d.length_m(1750,fpe,d.DB_MM,2 if delay else 1.6),n)
                    for delay,n in groups[name]]
        series.append((label,color,thresholds))
    X=lambda x:76+690*x/7
    Y=lambda n:300-240*n/18
    a=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 390" role="img" aria-labelledby="t d">',
       '<title id="t">Conditional full development length counts</title>',
       '<desc id="d">Step curves compare fully bonded and eight delayed strands using the historical example equation.</desc>',
       '<rect width="800" height="390" fill="white"/>',
       '<g font-family="Arial,sans-serif" font-size="13" fill="#24364a">',
       '<text x="76" y="25" font-size="17" font-weight="bold">Strands meeting trial development length</text>']
    for n in (0,3,6,9,12,15,18):
        y=Y(n)
        a.extend([f'<path d="M 76 {y:.2f} H 766" stroke="#dce4ec"/>',
                  f'<text x="63" y="{y+4:.2f}" text-anchor="end">{n}</text>'])
    for x in range(8):
        a.append(f'<text x="{X(x):.2f}" y="322" text-anchor="middle">{x}</text>')
    a.extend(['<text x="420" y="347" text-anchor="middle">Distance from girder end (m)</text>',
              '<text transform="translate(19 180) rotate(-90)" text-anchor="middle">Strands</text>'])
    for j,(label,col,thresholds) in enumerate(series):
        pts=[(0,0)]; n=0
        for x,count in sorted(thresholds):
            pts.extend([(x,n),(x,n+count)]);n+=count
        pts.append((7,n))
        coords=" ".join(f"{X(x):.2f},{Y(n):.2f}" for x,n in pts)
        a.extend([f'<polyline points="{coords}" fill="none" stroke="{col}" stroke-width="3"/>',
                  f'<path d="M {90+j*335} 374 h 24" stroke="{col}" stroke-width="3"/>',
                  f'<text x="{120+j*335}" y="378">{label}</text>'])
    a.append('</g></svg>')
    (HERE/"development_comparison.svg").write_text('\n'.join(a),encoding="utf-8")

if __name__=="__main__": main()
