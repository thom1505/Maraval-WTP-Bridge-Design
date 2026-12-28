import unittest
from vertical_alignment import trial, read_proxies, WATER, FREEBOARD, RUN
from itertools import product


class VerticalTests(unittest.TestCase):
    def test_example(self):
        row = trial(18, 1, 1.4, 17.532, 17.663, 20)
        self.assertAlmostEqual(row["minimum_structural_top_m"], 20.4)
        self.assertAlmostEqual(row["soffit_m"], 19)
        self.assertAlmostEqual(row["left_grade_pct"], 14.34)
        self.assertAlmostEqual(row["right_grade_pct"], -13.685)

    def test_invalid(self):
        for args in [(18, 1, 1.4, 17, 17, 0), (18, -1, 1.4, 17, 17, 20),
                     (18, 1, 0, 17, 17, 20), (float("nan"), 1, 1.4, 17, 17, 20)]:
            with self.assertRaises(ValueError):
                trial(*args)

    def test_inputs_and_cases(self):
        self.assertEqual(read_proxies(), (17.532, 17.663))
        self.assertEqual(len(list(product(WATER, FREEBOARD, RUN))), 36)


if __name__ == "__main__":
    unittest.main()
