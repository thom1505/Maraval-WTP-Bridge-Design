import math
import unittest

from screening import evaluate, flow, normal_depth


class ScreeningTests(unittest.TestCase):
    def test_depth_inverts_flow(self):
        for width in (15, 20, 30, 40, 50):
            for q in (50, 230.08639048226019, 700):
                self.assertTrue(math.isclose(flow(width, normal_depth(width, q)), q,
                                             rel_tol=1e-12))

    def test_opening_effect_at_fixed_approach(self):
        margins = [evaluate(230.08639048226019, b, 40)["energy_margin_m"]
                   for b in (15, 20, 25, 30)]
        self.assertEqual(margins, sorted(margins))

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            normal_depth(20, 0)
        with self.assertRaises(ValueError):
            evaluate(100, 30, 20)


if __name__ == "__main__":
    unittest.main()
