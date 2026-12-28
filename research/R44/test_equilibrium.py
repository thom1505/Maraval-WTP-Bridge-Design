import math
import unittest
from equilibrium_check import moment_equilibrium,axle_peak,live_moment,LANE,IM,MP,compare


class EquilibriumTests(unittest.TestCase):
    def test_single_point(self):
        self.assertAlmostEqual(moment_equilibrium(20,10,[(100,10)]),500)
        self.assertAlmostEqual(moment_equilibrium(20,5,[(100,10)]),250)
        self.assertAlmostEqual(moment_equilibrium(20,15,[(100,10)]),250)

    def test_support_and_offspan(self):
        for x in (0,20):
            self.assertAlmostEqual(moment_equilibrium(20,x,[(100,0),(100,20),(100,-1)]),0)
        with self.assertRaises(ValueError):
            moment_equilibrium(20,10,[(1,float("nan"))])
        with self.assertRaises(ValueError):
            moment_equilibrium(20,21,[])

    def test_symmetry(self):
        for span in (15,20,25):
            for fraction in (.12,.27,.41):
                self.assertAlmostEqual(axle_peak(span,span*fraction),
                                       axle_peak(span,span*(1-fraction)),places=8)

    def test_lane_and_dynamic_separation(self):
        span=20.; x=7.
        lane=LANE*x*(span-x)/2
        self.assertAlmostEqual(live_moment(span,x),MP*((1+IM)*axle_peak(span,x)+lane),places=8)

    def test_r09_comparison(self):
        rows=compare()
        self.assertEqual(len(rows),603)
        self.assertLess(max(abs(r["difference_kNm"]) for r in rows),1e-7)


if __name__=="__main__":
    unittest.main()
