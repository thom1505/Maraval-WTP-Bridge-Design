import math
import unittest
from scour_screen import critical_velocity,clear_water_depth,evaluate,cases


class ScourScreenTests(unittest.TestCase):
    def test_critical_velocity(self):
        self.assertAlmostEqual(critical_velocity(1.,.001),.619,places=10)

    def test_fhwa_example(self):
        # HEC-18 section 6.6.3, SI values rounded in the publication.
        self.assertAlmostEqual(clear_water_depth(368,91.4,.00024),6.89,delta=.02)

    def test_depth_scaling(self):
        y=clear_water_depth(50,15,.05)
        self.assertAlmostEqual(clear_water_depth(100,15,.05)/y,2**(6/7))
        self.assertAlmostEqual(clear_water_depth(50,30,.05)/y,2**(-6/7))

    def test_regime_gate(self):
        r=evaluate(100,15,2,.0005)
        self.assertEqual(r["regime"],"live-bed candidate")
        self.assertIsNone(r["positive_contraction_scour_m"])
        r=evaluate(25,15,2,.05)
        self.assertEqual(r["regime"],"clear-water candidate")
        self.assertGreaterEqual(r["positive_contraction_scour_m"],0)

    def test_boundary(self):
        q=critical_velocity(2,.005)*20*2
        self.assertEqual(evaluate(q,15,2,.005)["regime"],"boundary")

    def test_invalid(self):
        for args in [(0,15,.05),(50,-1,.05),(50,15,0),(50,15,float('nan')),(50,15,.0001)]:
            with self.assertRaises(ValueError):
                clear_water_depth(*args)

    def test_grid(self):
        rows=cases()
        self.assertEqual(len(rows),81)
        self.assertTrue(all(math.isfinite(r["opening_velocity_mps"]) for r in rows))
        self.assertTrue(all(r["equilibrium_depth_m"] is None for r in rows
                            if r["regime"]!="clear-water candidate"))


if __name__=="__main__":
    unittest.main()
