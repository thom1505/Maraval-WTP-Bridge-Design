"""Schematic projections of straight trial legs. Not a reinforcement drawing."""
from pathlib import Path
import end_zone_geometry as g
HERE=Path(__file__).resolve().parent

def main():
    c,pts=g.read_inputs(g.R22)
    poly=g.polygon(c); scale=.45
    a=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 460" role="img" aria-labelledby="t d">',
       '<title id="t">Conceptual straight-leg projections</title>',
       '<desc id="d">Cropped lower girder section showing a trial web-leg projection and a short bottom-flange projection. Hooks and anchorage are not shown.</desc>',
       '<rect width="920" height="460" fill="white"/>',
       '<defs><clipPath id="crop"><rect x="0" y="80" width="920" height="290"/></clipPath></defs>',
       '<g font-family="Arial,sans-serif" font-size="14" fill="#24364a">']
    for center,place,title in ((240,"web_outer","Web-leg projection"),(680,"flange_220","Flange-leg projection")):
        X=lambda x:center+scale*x
        Y=lambda y:100+(y-1000)*scale
        ps=" ".join(f"{X(x):.2f},{Y(y):.2f}" for x,y in poly)
        a.extend([f'<text x="{center}" y="33" text-anchor="middle" font-size="19" font-weight="bold">{title}</text>',
                  '<g clip-path="url(#crop)">',f'<polygon points="{ps}" fill="#e2e9ed" stroke="#52687a" stroke-width="1.5"/>'])
        for u,v in g.legs(c,place,12):
            a.append(f'<path d="M {X(u[0]):.2f} {Y(u[1]):.2f} L {X(v[0]):.2f} {Y(v[1]):.2f}" stroke="#b25426" stroke-width="{12*scale}" stroke-linecap="round"/>')
        for x,y in pts:
            a.append(f'<circle cx="{X(x):.2f}" cy="{Y(y):.2f}" r="{g.STRAND_D*scale/2:.2f}" fill="#176a9a" stroke="white" stroke-width=".6"/>')
        a.append('</g>')
    a.extend(['<circle cx="105" cy="402" r="5" fill="#176a9a"/><text x="119" y="407">Trial strands</text>',
              '<path d="M 295 402 h 25" stroke="#b25426" stroke-width="5"/><text x="330" y="407">Straight leg segments</text>',
              '<text x="460" y="442" text-anchor="middle">Lower 600 mm crop · conceptual only · hooks and anchorage omitted</text>','</g></svg>'])
    (HERE/"leg_projections.svg").write_text("\n".join(a),encoding="utf-8")
if __name__=="__main__": main()
