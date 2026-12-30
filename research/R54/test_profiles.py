"""Independent checks on the public profile data, using only Python's standard library."""
import json
import math
import unittest
from collections import defaultdict
from itertools import groupby
from resolution import DATA, read, trials, polygon, sides, side

mesh = {r['cell']:r for r in read('cell_footprints')}
profiles = defaultdict(list)
for r in read('stations'):
    profiles[r['profile']].append(r)


def coord(r):
    return float(r['east_local_m']),float(r['north_local_m'])


def point(key,station):
    return next(r for r in profiles[key] if float(r['station_m'])==station)


class TestProfiles(unittest.TestCase):
    def test_stations(self):
        self.assertEqual(sum(map(len,profiles.values())),2044)
        self.assertEqual(set(profiles),{'river','road','XS-180','XS-090','XS+000','XS+090','XS+180'})
        self.assertEqual(len(read('summary')),7)
        for r in read('summary'):
            rows=profiles[r['profile']]
            st=[float(a['station_m']) for a in rows]
            self.assertEqual(st[0],float(r['from_m']))
            self.assertEqual(st[-1],float(r['to_m']))
            self.assertAlmostEqual(st[-1]-st[0],float(r['length_m']))
            self.assertTrue(all(0<b-a<=1 for a,b in zip(st,st[1:])))
            z=[float(a['surface_EGM2008_m']) for a in rows]
            self.assertEqual([min(z),max(z),z[st.index(0)]],
                             [float(r[k]) for k in ('sample_min_m','sample_max_m','at_zero_m')])
            self.assertEqual(len({a['cell'] for a in rows}),int(r['distinct_cells']))

    def test_footprints_and_relief(self):
        self.assertEqual(len(mesh),33**2)
        for rows in profiles.values():
            for r in rows:
                cell=mesh[r['cell']]
                self.assertEqual(cell['surface_m'],r['surface_EGM2008_m'])
                for a,b in sides(polygon(cell)):
                    # Both coordinates and corner positions are rounded to 0.001 m.
                    self.assertGreaterEqual(side(coord(r),a,b)/math.dist(a,b),-0.002)
                x,y=map(int,r['cell'].split('-'))
                z=[float(mesh[f'{i:02d}-{j:02d}']['surface_m'])
                   for i in range(x-1,x+2) for j in range(y-1,y+2)]
                self.assertEqual((min(z),max(z)),(float(r['local_min_m']),float(r['local_max_m'])))

    def test_stepped_plots(self):
        for key,rows in profiles.items():
            groups=[(k,list(g)) for k,g in groupby(rows,lambda r:r['cell'])]
            runs=[r for r in read('cell_runs') if r['profile']==key]
            self.assertEqual([k for k,g in groups],[r['cell'] for r in runs])
            for (k,g),run in zip(groups,runs):
                for col in ('surface_EGM2008_m','local_min_m','local_max_m'):
                    self.assertEqual(g[0][col],run[col])
                self.assertLessEqual(float(run['from_m']),float(g[0]['station_m']))
                self.assertGreaterEqual(float(run['to_m']),float(g[-1]['station_m']))
            for a,b in zip(runs,runs[1:]):
                self.assertEqual(a['to_m'],b['from_m'])

    def test_cross_sections(self):
        for s in [-180,-90,0,90,180]:
            k=f'XS{s:+04d}'
            self.assertEqual(coord(point(k,0)),coord(point('river',s)))
            v,w=coord(point('river',s-30)),coord(point('river',s+30))
            d=(w[0]-v[0],w[1]-v[1])
            a,b=coord(point(k,-120)),coord(point(k,120))
            n=(b[0]-a[0],b[1]-a[1])
            self.assertAlmostEqual(math.hypot(*n),240,delta=0.002)
            self.assertLess(abs(d[0]*n[0]+d[1]*n[1])/math.hypot(*d)/240,0.00005)
            self.assertLess(d[0]*n[1]-d[1]*n[0],0)

    def test_map_join_and_origin(self):
        meta=json.loads((DATA/'method.json').read_text())
        a,b=meta['gap_stations_m']
        self.assertAlmostEqual(b-a,meta['gap_length_m'])
        for r in profiles['river']:
            self.assertEqual(int(r['on_join']),int(a<float(r['station_m'])<b))
        for k in ['river','road','XS+000']:
            r=point(k,0)
            self.assertEqual(coord(r),(0.,0.))
            self.assertEqual(r['cell'],meta['crossing']['cell'])
            self.assertEqual(float(r['surface_EGM2008_m']),51.215)

    def test_trials_and_dense_crosscheck(self):
        rows=list(trials())
        self.assertEqual(len(rows),18)
        self.assertEqual([{k:str(v) for k,v in r.items()} for r in rows],read('registration_trials'))
        for r in rows:
            dx,dy=r['east_shift_m'],r['north_shift_m']
            if dx==dy==0:
                cells={p['cell'] for p in profiles[r['profile']] if abs(float(p['station_m']))<=10}
                self.assertEqual(cells,{'17-17','18-17'})
                self.assertEqual(r['distinct_cells'],len(cells))
            if r['profile']=='XS+000':
                # Independent 1 cm sampling, no line clipping.
                x,y=coord(point('XS+000',120))
                near={k:polygon(mesh[k]) for k in ['17-16','18-16','17-17','18-17']}
                hits=defaultdict(int)
                for i in range(2000):
                    t=((i+.5)/100-10)/120
                    p=dx+t*x,dy+t*y
                    hit,=[k for k,poly in near.items() if all(side(p,a,b)>=0 for a,b in sides(poly))]
                    hits[hit]+=1
                self.assertEqual(len(hits),r['distinct_cells'])
                self.assertAlmostEqual(hits[r['centre_cell']]/100,r['length_in_centre_cell_m'],delta=.011)


if __name__=='__main__':
    unittest.main()
