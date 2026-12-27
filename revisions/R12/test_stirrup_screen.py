import json
import math
import unittest
from pathlib import Path
from stirrup_screen import screen

INPUTS = json.loads((Path(__file__).resolve().parent / "trial_inputs.json").read_text())


class StirrupTests(unittest.TestCase):
    def test_equilibrium_and_units(self):
        r = screen(583.05, 45, 0, INPUTS)
        reconstructed = r["Av_over_s_required_mm2_per_mm"] * 420 * 900 / 1000
        self.assertAlmostEqual(reconstructed, 583.05 / 0.9)
        self.assertAlmostEqual(r["trial_Av_mm2"], 2 * math.pi * 12**2 / 4)
        self.assertAlmostEqual(r["demand_only_spacing_mm"] *
                               r["Av_over_s_required_mm2_per_mm"], r["trial_Av_mm2"])

    def test_angle_and_concrete_sensitivity(self):
        a = screen(500, 30, 0, INPUTS)
        b = screen(500, 45, 0, INPUTS)
        c = screen(500, 45, 0.4, INPUTS)
        self.assertLess(a["Av_over_s_required_mm2_per_mm"], b["Av_over_s_required_mm2_per_mm"])
        self.assertAlmostEqual(c["Av_over_s_required_mm2_per_mm"],
                               0.6 * b["Av_over_s_required_mm2_per_mm"])

    def test_zero_residual(self):
        r = screen(500, 45, 1, INPUTS)
        self.assertEqual(r["Vs_required_kN"], 0)
        self.assertEqual(r["demand_only_spacing_mm"], "")

    def test_invalid(self):
        for args in [(-1, 45, 0), (1, 0, 0), (1, 90, 0), (1, 45, 1.1)]:
            with self.assertRaises(ValueError):
                screen(*args, INPUTS)


if __name__ == "__main__":
    unittest.main()
