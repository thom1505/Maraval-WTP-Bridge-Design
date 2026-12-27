import math
import unittest

from structural_screen import DEAD, point_influence, uniform_effects


class StructuralScreenTests(unittest.TestCase):
    def test_r04_baseline(self):
        self.assertAlmostEqual(sum(DEAD.values()), 116.6875)
        result = uniform_effects(20, sum(DEAD.values()))
        self.assertAlmostEqual(result["reaction_each_kN"], 1166.875)
        self.assertAlmostEqual(result["midspan_moment_kNm"], 5834.375)

    def test_unit_load_equilibrium(self):
        for x in (0, 3, 10, 17, 20):
            left, right, moment = point_influence(20, x)
            self.assertTrue(math.isclose(left + right, 1))
            self.assertGreaterEqual(moment, 0)
        self.assertEqual(point_influence(20, 10)[2], 5)

    def test_udl_from_influence(self):
        span = 20
        # Midspan moment influence line is triangular, with a vertex at L/2.
        area = (span / 2) * point_influence(span, span / 2)[2]
        self.assertAlmostEqual(area, uniform_effects(span, 1)["midspan_moment_kNm"])

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            uniform_effects(0, 1)
        with self.assertRaises(ValueError):
            point_influence(20, 21)


if __name__ == "__main__":
    unittest.main()
