import unittest
import end_zone_geometry as g

class GeometryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c,cls.pts=g.read_inputs(g.R22)

    def test_segment_distances(self):
        self.assertAlmostEqual(g.segment_distance((0,0),(10,0),(5,-2),(5,2)),0)
        self.assertAlmostEqual(g.segment_distance((0,0),(10,0),(0,3),(10,3)),3)
        self.assertAlmostEqual(g.point_segment((5,4),(0,0),(10,0)),4)

    def test_section_cover(self):
        poly=g.polygon(self.c)
        self.assertAlmostEqual(g.cover((-19,56),(-19,1544),poly,6),50)
        self.assertLess(g.cover((400,1400),(400,1500),poly,6),0)
        self.assertLessEqual(g.cover((0,100),(350,1400),poly,6),-6)

    def test_screen_counts_and_conflicts(self):
        rows,bench=g.run(self.c,self.pts)
        self.assertEqual((len(rows),len(bench)),(60,360))
        web=[r for r in rows if r["placement"].startswith("web")]
        flange=[r for r in rows if r["placement"].startswith("flange")]
        self.assertTrue(all(not r["geometric_screen_met"] for r in web))
        self.assertTrue(all(r["geometric_screen_met"] for r in flange))
        self.assertTrue(all(not r["anchorage_verified"] for r in bench))

    def test_nominal_area_and_benchmark(self):
        rows,bench=g.run(self.c,self.pts)
        a=next(r for r in rows if r["option"]=="web_outer_d12_n4")
        self.assertAlmostEqual(a["assumed_two_leg_area_mm2"],8*3.141592653589793*36,places=3)
        b=next(r for r in bench if r["option"]==a["option"] and r["assumed_transfer_force_kN"]==3600
               and r["assumed_steel_stress_MPa"]==120)
        self.assertAlmostEqual(b["nominal_two_leg_force_kN"],8*3.141592653589793*36*120/1000,places=3)
        self.assertEqual(b["historical_benchmark_kN"],144)

if __name__=="__main__": unittest.main()
