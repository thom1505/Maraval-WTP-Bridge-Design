import unittest
from integrated_screen import grade_interval, read_structure, calculate


class ScreenTests(unittest.TestCase):
    def test_reference_gap(self):
        c, lo, hi, ok, gap = grade_interval(18, 1, 1.4, 17.532, 17.663, 20, 20, 8)
        self.assertAlmostEqual(c, 20.4)
        self.assertAlmostEqual(hi, 19.132)
        self.assertFalse(ok)
        self.assertAlmostEqual(gap, 1.268)

    def test_longer_runs(self):
        _, lo, hi, ok, gap = grade_interval(18, 1, 1.4, 17.532, 17.663, 40, 40, 8)
        self.assertAlmostEqual(lo, 20.4)
        self.assertAlmostEqual(hi, 20.732)
        self.assertTrue(ok)
        self.assertEqual(gap, 0)

    def test_exact_boundary(self):
        self.assertTrue(grade_interval(0, 0, 1, 0, 0, 1, 1, 100)[3])

    def test_invalid(self):
        for args in [(0, 0, 1, 0, 0, 0, 1, 8), (float("nan"), 0, 1, 0, 0, 1, 1, 8)]:
            with self.assertRaises(ValueError):
                grade_interval(*args)

    def test_source_cases(self):
        rows = calculate(read_structure())
        self.assertEqual(len(rows), 108)
        for r in rows:
            self.assertAlmostEqual(r["midspan_ratio"], r["trial_midspan_Mu_kNm"] / r["model_phi_Mn_kNm"])
            self.assertEqual(r["both_arithmetic_screens_met"],
                             r["midspan_model_ratio_le_1"] and r["grade_clearance_interval_exists"])


if __name__ == "__main__":
    unittest.main()
