"""Clip local polylines to GLO-30 footprints to check the crossing at substation intervals.
No site heights, uncertainties or new raster observations are inferred here.
"""
from pathlib import Path
import csv
from itertools import product
from collections import defaultdict

DATA = Path(__file__).resolve().parent / "data"


def read(file):
    with (DATA / (file + ".csv")).open(newline="") as f:
        return list(csv.DictReader(f))


def polygon(row):
    return [(float(row[f'x{i}']), float(row[f'y{i}'])) for i in range(4)]


def sides(poly):
    return zip(poly, poly[1:]+poly[:1])


def side(p, a, b):
    return (p[0]-a[0])*(b[1]-a[1]) - (p[1]-a[1])*(b[0]-a[0])


def clip(p, q, poly):
    # Local raster corners are clockwise. Return the positive-length fraction.
    lo, hi = 0., 1.
    for a,b in sides(poly):
        f, g = side(p,a,b), side(q,a,b)
        if f < 0 and g < 0:
            return
        if f < 0:
            lo = max(lo, f/(f-g))
        if g < 0:
            hi = min(hi, f/(f-g))
    if hi > lo:
        return lo, hi


def axis(name):
    return [(float(d['station_m']),float(d['east_local_m']),float(d['north_local_m']))
            for d in read('local_axes') if d['profile']==name]


def intervals(axis_rows, cells, shift=(0.,0.), limit=10.):
    dx, dy = shift
    runs = []
    for (s,x,y),(t,u,v) in zip(axis_rows,axis_rows[1:]):
        if s >= limit or t <= -limit:
            continue
        p, q = (x+dx,y+dy), (u+dx,v+dy)
        for k, poly in cells.items():
            hit = clip(p,q,poly)
            if hit:
                a, b = max(-limit,s+hit[0]*(t-s)), min(limit,s+hit[1]*(t-s))
                if b-a > 1e-8:
                    runs.append((a,b,k))
    runs.sort()
    if abs(runs[0][0]+limit)>1e-7 or abs(runs[-1][1]-limit)>1e-7:
        raise ValueError("Trial extends outside published mesh")
    if any(abs(b-c)>1e-7 for (_,b,_),(c,_,_) in zip(runs,runs[1:])):
        raise ValueError("Gap or overlap in clipped intervals")
    return runs


def trials():
    mesh = {d['cell']:polygon(d) for d in read('cell_footprints')}
    z = {d['cell']:float(d['surface_m']) for d in read('cell_footprints')}
    for name in ('XS+000','road'):
        coords = axis(name)
        for dx,dy in product((-5,0,5),repeat=2):
            runs = intervals(coords,mesh,(dx,dy))
            lengths = defaultdict(float)
            for a,b,k in runs:
                lengths[k] += b-a
            origin = next(k for a,b,k in runs if a <= 0 < b)
            yield dict(profile=name,east_shift_m=dx,north_shift_m=dy,
                       centre_cell=origin,centre_surface_m=z[origin],
                       distinct_cells=len(lengths),
                       length_in_centre_cell_m=round(lengths[origin],3),
                       surface_spread_m=round(max(z[k] for k in lengths)-min(z[k] for k in lengths),3),
                       cells_in_order=' '.join(lengths))


if __name__ == '__main__':
    rows = list(trials())
    with (DATA/'registration_trials.csv').open('w',newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
