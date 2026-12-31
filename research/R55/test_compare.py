"""Tests use only public project files and the Python standard library."""
import math
import tempfile
import unittest
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
from compare import Geometry, HERE, R30, cases, distances, locate, metrics, read, run


class ComparisonTests(unittest.TestCase):
    def setUp(self):
        self.g=Geometry()
        self.rows=self.g.compare(self.g.symbol)

    def test_transcriptions(self):
        labels=read(HERE/'label_audit.csv')
        history={r['label_id']:r for r in read(R30/'label_observations.csv')}
        self.assertEqual([int(r['label_id']) for r in labels],list(range(25)))
        self.assertEqual(sum(int(r['glyph_count']) for r in labels),144)
        excluded=[(r['label_id'],r['printed_m']) for r in labels if r['compare']=='no']
        self.assertEqual(excluded,[('6','17.608'),('11','16.071'),('17','19.95'),('18','19.978')])
        self.assertEqual(set(history),{r['label_id'] for r in self.rows})
        self.assertEqual(len(self.rows),21)
        for r in self.rows:
            self.assertEqual(float(history[r['label_id']]['printed_level_m']),float(r['printed_m']))

    def test_axis_stationing(self):
        for k,s in [('road',29.356),('river',24.706)]:
            line=self.g.axes[k]
            self.assertAlmostEqual(self.g.zero[k],s,places=3)
            pos=locate(line,distances(line,self.g.scale),self.g.zero[k])
            self.assertLess(math.dist(pos,self.g.origin),1e-9)
        self.assertAlmostEqual(math.hypot(*self.g.symbol),2.405,places=3)
        self.assertEqual(self.g.xy(self.g.origin,(0,0)),(0,0))
        self.assertRaises(ValueError,locate,[(0,0),(1,1)],[0,1],2)

    def test_raster_replay_and_limits(self):
        self.assertEqual(self.g.check_r37(),20)
        self.assertEqual(self.g.pixel((0,0)),('17-17',51.215))
        self.assertRaises(ValueError,self.g.pixel,(800,800))
        self.assertEqual(len(set(r['cell'] for r in self.rows)),7)
        for r in self.rows:
            self.assertAlmostEqual(r['raw_difference_m'],r['surface_EGM2008_m']-float(r['printed_m']))

    def test_moved_anchor(self):
        alt=self.g.compare((0,0))
        ids=[a['label_id'] for a,b in zip(self.rows,alt) if a['cell']!=b['cell']]
        self.assertEqual(len(ids),2)
        self.assertEqual(metrics(alt)['cells'],6)
        near=lambda rows:[r for r in rows if abs(r['relative_station_m'])<=10]
        self.assertEqual(len(near(alt)),5)
        self.assertEqual(metrics(near(self.rows))['min_possible_max_abs_residual_m'],1.133)
        self.assertEqual(metrics(near(alt))['min_possible_max_abs_residual_m'],1.2)

    def test_minimax(self):
        for _,xy,text,angle in cases(self.g):
            rows=self.g.compare(xy,text,angle)
            d=[r['raw_difference_m'] for r in rows]
            best=(min(d)+max(d))/2
            residual=lambda shift:max(abs(x-shift) for x in d)
            self.assertAlmostEqual(residual(best),metrics(rows)['min_possible_max_abs_residual_m'])
            self.assertGreater(residual(best+0.01),residual(best))
            self.assertGreater(residual(best-0.01),residual(best))
        self.assertEqual(metrics(self.rows)['min_possible_max_abs_residual_m'],9.43)

    def test_cell_omissions(self):
        results=read(HERE/'omit_one_cell.csv')
        original=[r for r in results if r['case']=='R37_symbol']
        self.assertEqual(len(original),7)
        self.assertEqual(min(float(r['min_possible_max_abs_residual_m']) for r in original),3.249)
        self.assertEqual(sum(21-int(r['labels']) for r in original),21)

    def test_repeatability(self):
        with tempfile.TemporaryDirectory() as dest, redirect_stdout(StringIO()):
            run(Path(dest))
            self.assertEqual(len(list(Path(dest).glob('*.csv'))),4)
            for f in Path(dest).glob('*.csv'):
                self.assertEqual(read(f),read(HERE/f.name))
        self.assertEqual(len(read(HERE/'sensitivity.csv')),52)


if __name__=='__main__':
    unittest.main()
