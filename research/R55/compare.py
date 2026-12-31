"""Compare two approximate drawing placements using only the public project data.

All horizontal coordinates are local offsets. No vertical conversion or hydraulic
geometry is produced. Run with Python 3.10+ from any working directory.
"""
from bisect import bisect_right
from itertools import accumulate, pairwise, product
from pathlib import Path
from statistics import median
import csv
import json
import math

HERE = Path(__file__).resolve().parent
SRC = HERE.parent
R30 = SRC / 'R30'
R54 = SRC / 'R54/data'


def read(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def write(path, rows):
    with path.open('w', newline='') as f:
        w = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def diff(p,q):
    return p[0]-q[0],p[1]-q[1]


def cross(p,q):
    return p[0]*q[1] - p[1]*q[0]


def along(p,q,t):
    return p[0]+t*(q[0]-p[0]), p[1]+t*(q[1]-p[1])


def distances(points, scale):
    return [0.] + list(accumulate(math.dist(a,b)*scale for a,b in pairwise(points)))


def locate(points, stations, station):
    # File stations are rounded to 1 mm, including the endpoints.
    if station < stations[0]-.00051 or station > stations[-1]+.00051:
        raise ValueError('Station exceeds drawing trace')
    s = min(max(station,stations[0]),stations[-1])
    i = min(bisect_right(stations,s)-1,len(points)-2)
    return along(points[i],points[i+1],(s-stations[i])/(stations[i+1]-stations[i]))


def intersection(axes, scale):
    road, river = axes['road'], axes['river']
    rs, vs = distances(road,scale), distances(river,scale)
    found = []
    for i,(p,q) in enumerate(pairwise(road)):
        for j,(u,v) in enumerate(pairwise(river)):
            a,b,d = diff(q,p),diff(v,u),diff(u,p)
            det = cross(a,b)
            if abs(det) < 1e-12:
                continue
            t,r = cross(d,b)/det, cross(d,a)/det
            if 0 <= t <= 1 and 0 <= r <= 1:
                s = {'road':rs[i]+t*(rs[i+1]-rs[i]),'river':vs[j]+r*(vs[j+1]-vs[j])}
                found.append((along(p,q,t),s))
    if len(found)!=1:
        raise ValueError('Expected one crossing in the drawing')
    return found[0]


class Geometry:
    def __init__(self):
        drawing=json.loads((R30/'reference_axes.json').read_text())
        self.scale=drawing['metres_per_point']
        self.axes=drawing['axes']
        self.origin,self.zero=intersection(self.axes,self.scale)
        # R37 symbol is a vertex of the R54 road trace, just before its zero.
        trace=json.loads((SRC/'R37/context_trace.json').read_text())
        idx=trace['points_px'].index(trace['bridge_symbol_anchor_px'])
        road=[r for r in read(R54/'local_axes.csv') if r['profile']=='road']
        if len(road)!=len(trace['points_px'])+1 or float(road[idx+1]['station_m'])!=0.:
            raise ValueError('Review the R37 anchor convention')
        self.symbol=tuple(float(road[idx][k]) for k in ['east_local_m','north_local_m'])
        self.grid=[]
        for d in read(R54/'cell_footprints.csv'):
            v=[(float(d[f'x{i}']),float(d[f'y{i}'])) for i in range(4)]
            # Retain only quadrilaterals near the drawing for lookups.
            if math.hypot(*v[0])<180:
                self.grid.append((d['cell'],float(d['surface_m']),v))

    def xy(self, p, shift, angle=0):
        x,y=diff(p,self.origin)
        c,s=math.cos(math.radians(angle)),math.sin(math.radians(angle))
        return (shift[0]+self.scale*(c*x+s*y),shift[1]+self.scale*(s*x-c*y))

    def pixel(self, xy):
        hits=[]
        for name,z,v in self.grid:
            if abs(v[0][0]-xy[0])>33 or abs(v[0][1]-xy[1])>33:
                continue
            # Clockwise local quadrilaterals. Check all four edges.
            if all(cross(diff(b,a),diff(xy,a))<=0 for a,b in pairwise(v+[v[0]])):
                hits.append((name,z))
        if len(hits)!=1:
            raise ValueError(f'Outside mesh or ambiguous edge at {xy}')
        return hits[0]

    def check_r37(self):
        count=0
        for name,pts in self.axes.items():
            stations=distances(pts,self.scale)
            for r in read(SRC/'R37'/f'{name}_dem_profile.csv'):
                p=locate(pts,stations,float(r['drawing_axis_station_m']))
                _,z=self.pixel(self.xy(p,self.symbol))
                if z!=float(r['dem_surface_m_egm2008']):
                    raise ValueError('Failed R37 replay')
                count+=1
        return count

    def compare(self,anchor,text=False,angle=0):
        labels={d['label_id']:d for d in read(HERE/'label_audit.csv') if d['compare']=='yes'}
        result=[]
        for name,pts in self.axes.items():
            ss=distances(pts,self.scale)
            for row in read(R30/f'{name}_label_profile.csv'):
                key=row['label_id']
                d=labels.pop(key)
                level=float(d['printed_m'])
                if level!=float(row['printed_level_m']):
                    raise ValueError('Label mismatch')
                s=float(row['station_m'])
                p=(float(row['projected_x_pt']),float(row['projected_y_pt']))
                if math.dist(p,locate(pts,ss,s))*self.scale>.001:
                    raise ValueError('Projected point disagrees with station')
                if text:
                    p=float(d['text_x_pt']),float(d['text_y_pt'])
                x,y=self.xy(p,anchor,angle)
                cell,z=self.pixel((x,y))
                result.append(dict(trace=name,label_id=key,layout_station_m=s,
                    relative_station_m=round(s-self.zero[name],3),label_offset_m=row['label_offset_m'],
                    x_local_m=round(x,4),y_local_m=round(y,4),cell=cell,
                    printed_m=d['printed_m'],surface_EGM2008_m=z,raw_difference_m=round(z-level,3)))
        if labels:
            raise ValueError('Missing label projections')
        return result


def metrics(rows):
    differences=[r['raw_difference_m'] for r in rows]
    lo,hi=min(differences),max(differences)
    # For d_i = surface minus label, any single shift leaves at least
    # half the range as a maximum absolute residual (triangle inequality).
    return dict(labels=len(rows),cells=len({r['cell'] for r in rows}),
                min_difference_m=lo,median_difference_m=round(median(differences),4),
                max_difference_m=hi,min_possible_max_abs_residual_m=round((hi-lo)/2,4))


def cases(g):
    yield 'R37_symbol',g.symbol,False,0
    yield 'R54_crossing',(0.,0.),False,0
    yield 'R37_text_centres',g.symbol,True,0
    for x,y in product((-5,0,5),repeat=2):
        if x or y:
            yield f'shift_E{x:+d}_N{y:+d}',(g.symbol[0]+x,g.symbol[1]+y),False,0
    for angle in [-5,5]:
        yield f'rotate_{angle:+d}',g.symbol,False,angle


def run(out=HERE):
    g=Geometry()
    matched=g.check_r37()
    grouped=[]
    omitted=[]
    print('Drawing intersection in metres from each drawing start',g.zero)
    print('Replayed R37 stations',matched)
    reference=None
    for tag,anchor,text,angle in cases(g):
        rows=g.compare(anchor,text,angle)
        if reference is None:
            reference=rows
        if tag in ('R37_symbol','R54_crossing'):
            write(out/(tag+'.csv'),rows)
            for cell in sorted({r['cell'] for r in rows}):
                remaining=[r for r in rows if r['cell']!=cell]
                omitted.append(dict(case=tag,excluded_cell=cell,**metrics(remaining)))
        for subset in ['road','river','combined','within_10m']:
            def keep(r):
                if subset=='within_10m':
                    return abs(r['relative_station_m'])<=10
                return subset=='combined' or r['trace']==subset
            filtered=[r for r in rows if keep(r)]
            changed=sum(a['cell']!=b['cell'] for a,b in zip(reference,rows) if keep(a))
            grouped.append(dict(case=tag,trace=subset,changed_cells_by_label=changed,
                                **metrics(filtered)))
    write(out/'sensitivity.csv',grouped)
    write(out/'omit_one_cell.csv',omitted)


if __name__=='__main__':
    run()
