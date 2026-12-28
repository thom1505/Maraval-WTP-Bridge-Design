import math
import unittest
from normal_depth import geometry, solve, discharge, validate_section

P = [(-26., 8.), (-10., 0.), (10., 0.), (26., 8.)]


class NormalDepthTests(unittest.TestCase):
    def test_trapezoid_geometry(self):
        a, p, w = geometry(P, 3)
        self.assertAlmostEqual(a, 78)
        self.assertAlmostEqual(p, 20 + 6*math.sqrt(5))
        self.assertAlmostEqual(w, 32)

    def test_inverse(self):
        q = 78 * (78/(20+6*math.sqrt(5)))**(2/3) * math.sqrt(.003)/.045
        r = solve(P, q, .045, .003)
        self.assertAlmostEqual(r["stage_m"], 3)
        self.assertAlmostEqual(r["velocity_m_s"], q/78)

    def test_no_extrapolation(self):
        q = discharge(P, 8, .04, .003)
        self.assertEqual(solve(P, q*1.01, .04, .003)["status"], "exceeds_bank_limit_conveyance")
        self.assertAlmostEqual(solve(P, q, .04, .003)["stage_m"], 8)

    def test_datum_shift(self):
        shifted = [(x, z+100) for x,z in P]
        a = solve(P, 100, .04, .003)
        b = solve(shifted, 100, .04, .003)
        self.assertAlmostEqual(b["stage_m"]-a["stage_m"], 100)
        self.assertAlmostEqual(a["depth_m"], b["depth_m"])

    def test_invalid(self):
        for points in [[(0,0),(1,2),(2,0)], [(0,2),(0,0),(2,2)], [(0,2),(1,0),(2,1),(3,0),(4,2)]]:
            with self.assertRaises(ValueError):
                validate_section(points)
        for q,n,s in [(0,.04,.01),(10,0,.01),(10,.04,float("nan"))]:
            with self.assertRaises(ValueError):
                solve(P,q,n,s)


if __name__ == "__main__":
    unittest.main()
