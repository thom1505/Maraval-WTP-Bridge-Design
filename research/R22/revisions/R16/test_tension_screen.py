import json
import unittest
from pathlib import Path
from tension_screen import historical_tension_limits, uniform_moment, screen, KSI_TO_MPA
from concrete_strength_screen import material_case

ROOT = Path(__file__).resolve().parent
C = json.loads((ROOT.parent / "R10" / "trial_inputs.json").read_text())
O = json.loads((ROOT.parent / "R15" / "trial_inputs.json").read_text())
C, _ = material_case(C, O)


class TensionTests(unittest.TestCase):
    def test_limits_units(self):
        m, s, fr = historical_tension_limits(4 * KSI_TO_MPA)
        self.assertAlmostEqual(m, 0.19 * 2 * KSI_TO_MPA)
        self.assertLess(s, m)
        self.assertGreater(fr, m)

    def test_moment_symmetry(self):
        self.assertAlmostEqual(uniform_moment(10, 20, 5), uniform_moment(10, 20, 15))
        self.assertAlmostEqual(uniform_moment(10, 20, 10), 10 * 20**2 / 8)

    def test_service_factors(self):
        r = screen(20, 0.5, 0.35, C)
        for fibre in ("top", "bottom"):
            p = r[f"permanent_{fibre}_compression_MPa"]
            i = r[f"service_I_{fibre}_compression_MPa"]
            iii = r[f"service_III_{fibre}_compression_MPa"]
            self.assertAlmostEqual(iii, p + 0.8 * (i - p))

    def test_share_scaling(self):
        a, b = screen(20, 0.5, 0.25, C), screen(20, 0.5, 0.5, C)
        self.assertAlmostEqual(2 * a["live_moment_kNm_IM_MP"], b["live_moment_kNm_IM_MP"])

    def test_invalid(self):
        with self.assertRaises(ValueError):
            screen(20, 0, 0.35, C)
        with self.assertRaises(ValueError):
            historical_tension_limits(-1)


if __name__ == "__main__":
    unittest.main()

