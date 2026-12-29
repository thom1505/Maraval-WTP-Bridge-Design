import math
import unittest
import service_check as sc
import shear_demand as sd


class ServiceTests(unittest.TestCase):
    def test_zero_and_linearity(self):
        self.assertEqual(sc.cracked_stress(0, 200)["steel_MPa"], 0)
        a, b = sc.cracked_stress(10, 200), sc.cracked_stress(20, 200)
        self.assertAlmostEqual(b["steel_MPa"], 2*a["steel_MPa"])
        self.assertAlmostEqual(b["concrete_MPa"], 2*a["concrete_MPa"])

    def test_transformed_section_equilibrium(self):
        row = sc.cracked_stress(15, 200)
        c, d, n = row["neutral_axis_mm"], 142, sc.ES/sc.EC
        self.assertAlmostEqual(sc.B*c*c/2, n*row["steel_mm2_per_m"]*(d-c), places=6)

    def test_invalid_inputs(self):
        for moment, spacing in ((-1, 200), (10, 0), (math.nan, 100)):
            with self.assertRaises(ValueError):
                sc.cracked_stress(moment, spacing)
        with self.assertRaises(ValueError):
            sc.service_demand({}, 0)

    def test_service_uses_unfactored_permanent_load(self):
        section = dict(dead_integral=2, live_low=(-1, 0), live_high=(1, 0))
        lo, hi = sc.service_demand(section, 1.5)
        dead = 2*(sc.r49.SLAB+sc.r49.SURFACING)
        self.assertAlmostEqual((lo+hi)/2, dead)


class ShearTests(unittest.TestCase):
    def test_overhang_uniform(self):
        self.assertAlmostEqual(sd.uniform_shear(-1.4), -.25)
        self.assertAlmostEqual(sd.uniform_shear(1.4), .25)

    def test_shear_jump(self):
        t = .25
        self.assertAlmostEqual(sd.unit_shear(t, t, False)-sd.unit_shear(t, t, True), 1)

    def test_support_cut_rejected(self):
        with self.assertRaises(ValueError):
            sd.unit_shear(0, .3)

    def test_extrema_contain_dense_samples(self):
        limit = sd.HALF-sd.r48.EDGE_SETBACK-sd.r48.WHEEL_SPACING/2
        for t in (-.825, -.375, .142, .825):
            (lo, _), (hi, _) = sd.wheel_extrema(t)
            for i in range(1001):
                value = sd.wheel_shear(t, -limit+2*limit*i/1000)
                self.assertLessEqual(lo-1e-8, value)
                self.assertGreaterEqual(hi+1e-8, value)


if __name__ == "__main__":
    unittest.main()
