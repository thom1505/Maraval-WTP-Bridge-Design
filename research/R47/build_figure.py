"""Draw the constructed R47 example at its second supplied water level."""
import json
from pathlib import Path
from opening_geometry import run

HERE=Path(__file__).resolve().parent
cfg=json.loads((HERE/"synthetic/opening.json").read_text())
run(cfg)
bed,soffit,stage=cfg["bed"],cfg["soffit"],cfg["stage_m"][1]
xmin,xmax=soffit[0][0],soffit[-1][0]
X=lambda x:80+600*(x-xmin)/(xmax-xmin)
Y=lambda z:300-48*z
def line(points):
    return " ".join(f"{X(x):.2f},{Y(z):.2f}" for x,z in points)
bedline=line(bed)
soffitline=line(soffit)
bottom=line([bed[-1],(xmax,-.5),(xmin,-.5),bed[0]])
above=line([soffit[-1],(xmax,5),(xmin,5),soffit[0]])
water_y=Y(stage)
ticks="".join(f'<text x="70" y="{Y(z)+4}" text-anchor="end" font-size="11">{z}</text>' for z in range(6))
ticks+="".join(f'<text x="{X(x)}" y="320" text-anchor="middle" font-size="11">{x}</text>' for x in range(0,11,2))
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 380" role="img">
<defs><clipPath id="aboveBed"><polygon points="{bedline} {bottom}"/></clipPath>
<clipPath id="belowSoffit"><polygon points="{soffitline} {above}"/></clipPath></defs>
<rect width="760" height="380" fill="white"/>
<g font-family="sans-serif" fill="#17304b">
{ticks}
<text x="380" y="28" font-size="17" text-anchor="middle">Synthetic opening at a supplied water level</text>
<g clip-path="url(#aboveBed)"><rect x="80" y="{water_y}" width="600" height="{324-water_y}" fill="#e7ad69" opacity=".7"/>
<g clip-path="url(#belowSoffit)"><rect x="80" y="{water_y}" width="600" height="{324-water_y}" fill="#75c8d3"/></g></g>
<polyline points="{bedline}" stroke="#a6522d" stroke-width="3" fill="none"/>
<polyline points="{soffitline}" stroke="#17304b" stroke-width="4" fill="none"/>
<path d="M80 {water_y} H680" stroke="#007e83" stroke-width="2" stroke-dasharray="6 4"/>
<text x="82" y="{water_y-7}" font-size="12">Supplied stage</text>
<text x="82" y="91" font-size="12">Soffit</text>
<text x="385" y="336" font-size="13" text-anchor="middle">Opening station (m)</text>
<text x="20" y="205" font-size="13" transform="rotate(-90 20 205)" text-anchor="middle">Elevation (m)</text>
<rect x="165" y="350" width="15" height="12" fill="#75c8d3"/><text x="187" y="361" font-size="12">Geometric open area</text>
<rect x="400" y="350" width="15" height="12" fill="#e7ad69"/><text x="422" y="361" font-size="12">Area above soffit</text>
</g></svg>'''
(HERE/"synthetic/opening.svg").write_text(svg,encoding="utf-8")
