import unittest
from deck_bending import (moment,uniform_integral,section,demand,wheel_effect,
                          HALF,r48,STRIP_WIDTHS)


class DeckBendingTests(unittest.TestCase):
    def test_support_load(self):
        for x in r48.SUPPORTS:
            for t in (-HALF,-.6,0.,.6,HALF):
                self.assertAlmostEqual(moment(t,x),0.,places=12)

    def test_midbay_point(self):
        self.assertAlmostEqual(moment(-.6,-.6),.24375,places=12)

    def test_overhang(self):
        self.assertAlmostEqual(moment(-1.2,-HALF),-.45,places=12)
        self.assertAlmostEqual(uniform_integral(-1.2),-.45**2/2,places=12)

    def test_uniform_beam(self):
        expected=-1.2**2/8+.45**2/4
        self.assertAlmostEqual(uniform_integral(0),expected,places=12)
        self.assertAlmostEqual(uniform_integral(HALF),0.,places=12)

    def test_symmetry(self):
        for t,x in [(-1.3,-1.5),(-.6,.3),(.2,-.7)]:
            self.assertAlmostEqual(moment(t,x),moment(-t,-x),places=12)

    def test_wheel_envelope(self):
        limit=HALF-r48.EDGE_SETBACK-r48.WHEEL_SPACING/2
        for t in (-1.4,-1.2,-.6,0.,.6,1.2):
            sec=section(t)
            for i in range(201):
                m=wheel_effect(t,-limit+2*limit*i/200)
                self.assertGreaterEqual(m,sec["live_low"][0]-1e-9)
                self.assertLessEqual(m,sec["live_high"][0]+1e-9)

    def test_width_sensitivity(self):
        sec=section(-.6)
        a,b=demand(sec,1),demand(sec,2)
        self.assertAlmostEqual(a["upper_kNm_per_m"]-a["factored_dead_kNm_per_m"],
            2*(b["upper_kNm_per_m"]-b["factored_dead_kNm_per_m"]),places=10)
        with self.assertRaises(ValueError):
            demand(sec,0)


if __name__=="__main__":
    unittest.main()
