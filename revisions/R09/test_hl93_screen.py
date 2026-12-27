import unittest
import hl93_screen as h


class ScreeningTests(unittest.TestCase):
    def test_influence(self):
        self.assertAlmostEqual(h.influence(20, 10, 10, "moment"), 5)
        self.assertAlmostEqual(h.influence(20, 10, 5, "moment"), 2.5)
        self.assertEqual(h.influence(20, 10, -1, "moment"), 0)
        for z in (0, 3, 10, 20):
            self.assertAlmostEqual(h.influence(20, 10, z, "left_reaction") +
                                   h.influence(20, 10, z, "right_reaction"), 1)

    def test_axle_models(self):
        models = list(h.vehicles())
        self.assertEqual(len(models), 35)
        self.assertAlmostEqual(sum(p for _, p in models[0][1]), 72 * h.KIP_KN)
        self.assertAlmostEqual(sum(p for _, p in models[-1][1]), 50 * h.KIP_KN)

    def test_impact_and_presence(self):
        e = h.envelope_at(20, 10, "moment")
        self.assertAlmostEqual(e["live_with_IM"], 1.33 * e["axle_static"] + e["lane"])
        self.assertAlmostEqual(e["live_with_IM_and_MP"], 1.2 * e["live_with_IM"])
        self.assertAlmostEqual(e["lane"], h.LANE * 20**2 / 8)

    def test_symmetry_and_dead(self):
        r = h.span_results(20)
        self.assertAlmostEqual(r["left_live_kN_IM"], r["right_live_kN_IM"])
        self.assertAlmostEqual(r["dead_midspan_kNm"], 116.6875 * 20**2 / 8)
        self.assertGreaterEqual(r["live_peak_kNm_IM"], r["live_midspan_kNm_IM"])

    def test_invalid_span(self):
        with self.assertRaises(ValueError):
            h.influence(0, 0, 0, "moment")


if __name__ == "__main__":
    unittest.main()
