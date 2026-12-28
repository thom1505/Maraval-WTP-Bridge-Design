"""R33 hydraulic sensitivity and freeboard worksheet. No hydraulic model is calibrated."""
import argparse
import csv
import itertools
import json
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent
R05=HERE.parent.parent/'revisions'/'R05'/'summary.csv'
G=9.81

def scenario_peaks(path=R05):
    with Path(path).open(newline='',encoding='utf-8') as f:
        rows=sorted(csv.DictReader(f),key=lambda r:float(r['peak_m3_s']))
    if len(rows)!=36 or len({r['scenario'] for r in rows})!=36:
        raise ValueError('Expected 36 unique R05 scenarios')
    return [(rows[i]['scenario'],float(rows[i]['peak_m3_s'])) for i in (0,17,35)]

def rectangle(q,opening,depth,skew,blockage):
    vals=(q,opening,depth,skew,blockage)
    if not all(math.isfinite(v) for v in vals):
        raise ValueError('Inputs must be finite')
    if min(q,opening,depth)<=0 or not 0<=skew<90 or not 0<=blockage<1:
        raise ValueError('Invalid flow, geometry or blockage')
    projected=opening*math.cos(math.radians(skew))
    net=projected*(1-blockage)
    area=net*depth
    velocity=q/area
    yc=((q/net)**2/G)**(1/3)
    return dict(projected_width_m=projected,net_width_m=net,area_m2=area,
                velocity_m_s=velocity,froude=velocity/math.sqrt(G*depth),
                critical_depth_m=yc,min_specific_energy_m=1.5*yc)

def calculate():
    rows=[]
    for (name,q),b,y,angle,block in itertools.product(
        scenario_peaks(),(10.,12.,15.,20.),(1.5,2.5,3.5),(0.,15.,30.),(0.,.2)):
        rows.append(dict(r05_scenario=name,q_m3_s=q,trial_clear_width_m=b,
                         assumed_depth_m=y,skew_deg=angle,blockage_fraction=block,
                         **rectangle(q,b,y,angle,block)))
    return rows

def clearance(data):
    """Conditional arithmetic only. Datum identifiers must match exactly."""
    names=('deck_structural_top_m','water_surface_m','structural_depth_m','required_freeboard_m')
    missing=[k for k in names if data.get(k) is None]
    datums=(data.get('deck_datum'),data.get('water_datum'))
    if not all(isinstance(d,str) and d.strip() for d in datums):
        missing.append('matching datum identifiers')
    if missing:
        return dict(status='incomplete',missing=missing)
    if datums[0].strip()!=datums[1].strip():
        return dict(status='datum_mismatch')
    if not all(isinstance(data[k],(int,float)) and not isinstance(data[k],bool)
               and math.isfinite(data[k]) for k in names):
        raise ValueError('Levels and dimensions must be finite numbers')
    top,water,depth,free=(data[k] for k in names)
    if depth<=0 or free<0: raise ValueError('Invalid structural depth or freeboard')
    soffit=top-depth
    available=soffit-water
    return dict(status='conditional_arithmetic',soffit_m=soffit,
                available_freeboard_m=available,margin_m=available-free,
                required_structural_top_m=water+free+depth,
                criterion_source=data.get('criterion_source',''),
                note='Inputs and datum must be independently verified. No design approval.')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--clearance-input',type=Path)
    a=p.parse_args()
    if a.clearance_input:
        print(json.dumps(clearance(json.loads(a.clearance_input.read_text())),indent=2))
        return
    rows=calculate()
    with (HERE/'hydraulic_sensitivity.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print(f'{len(rows)} illustrative cases written')

if __name__=='__main__': main()
