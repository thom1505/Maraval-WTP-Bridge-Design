import math
import unittest
from shear_screen import sectional_screen, calculate


class ShearTests(unittest.TestCase):
    def test_45_degree_units(self):
        r=sectional_screen(500,45,150,1107,226,420,200,45,.9)
        self.assertAlmostEqual(r["Vs_kN"],226*420*1107/200/1000)
        self.assertAlmostEqual(r["nominal_cap_kN"],.25*45*150*1107/1000)
        self.assertAlmostEqual(r["factored_screen_kN"],.9*r["Vs_kN"])

    def test_cap_and_spacing(self):
        r=sectional_screen(5000,45,150,1107,226,420,10,45,.9)
        self.assertTrue(r["demand_above_factored_cap"])
        self.assertAlmostEqual(r["factored_screen_kN"],.9*r["nominal_cap_kN"])

    def test_invalid(self):
        for theta in (0,90,float("nan")):
            with self.assertRaises(ValueError):
                sectional_screen(500,45,150,1107,226,420,200,theta,.9)

    def test_grid(self):
        rows=calculate()
        self.assertEqual(len(rows),144)
        self.assertTrue(all(math.isfinite(r["demand_ratio"]) for r in rows))


if __name__=="__main__":
    unittest.main()
