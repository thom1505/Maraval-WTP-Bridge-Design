import json
import unittest
from pathlib import Path
from deflection_screen import uniform_delta, point_midspan, truck_peak, screen
from hl93_screen import vehicles

ROOT = Path(__file__).resolve().parent
C = json.loads((ROOT.parent / "R10" / "trial_inputs.json").read_text())
O = json.loads((ROOT / "trial_inputs.json").read_text())


class DeflectionTests(unittest.TestCase):
    def test_uniform_and_point(self):
        self.assertAlmostEqual(uniform_delta(2, 10, 1000), 5*2*10**4/(384*1000))
        self.assertAlmostEqual(point_midspan(20, 10), 20**3/48)
        self.assertEqual(point_midspan(20, -1), 0)
        self.assertAlmostEqual(point_midspan(20, 3), point_midspan(20, 17))

    def test_peak_bounds_sampled_trucks(self):
        peak = truck_peak(20)[0]
        for name, axles in vehicles():
            if not name.startswith("truck_"):
                continue
            for i in range(-50, 201):
                val = sum(p * point_midspan(20, i/10+d) for d, p in axles)
                self.assertLessEqual(val, peak + 1e-7)

    def test_stage_sums_and_modulus(self):
        a = screen(20, 32, 1, C, O)
        b = screen(20, 64, 1, C, O)
        self.assertAlmostEqual(a["live_midspan_proxy_mm"], 2*b["live_midspan_proxy_mm"])
        self.assertAlmostEqual(a["wet_deck_net_mm"], a["transfer_net_mm"] + a["wet_deck_increment_mm"])
        self.assertAlmostEqual(a["service_permanent_net_mm"], a["wet_deck_net_mm"] +
                               a["post_composite_loss_increment_mm"] + a["superimposed_dead_increment_mm"])

    def test_lane_scaling(self):
        a, b = screen(20, 32, 1, C, O), screen(20, 32, 2, C, O)
        self.assertAlmostEqual(2*a["live_midspan_proxy_mm"], b["live_midspan_proxy_mm"])
        self.assertAlmostEqual(a["service_permanent_net_mm"], b["service_permanent_net_mm"])

    def test_invalid(self):
        with self.assertRaises(ValueError):
            screen(0, 32, 1, C, O)
        with self.assertRaises(ValueError):
            uniform_delta(1, 10, 0)


if __name__ == "__main__":
    unittest.main()
