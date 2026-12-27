import json
import unittest
from pathlib import Path
from long_term_screen import screen
from deflection_screen import screen as elastic_screen

ROOT = Path(__file__).resolve().parent
C = json.loads((ROOT.parent / "R10" / "trial_inputs.json").read_text())
E = json.loads((ROOT.parent / "R13" / "trial_inputs.json").read_text())
O = json.loads((ROOT / "trial_inputs.json").read_text())


class LongTermTests(unittest.TestCase):
    def test_zero_creep_matches_r13(self):
        a = screen(20, 0.2, 0, 0, C, E, O)
        b = elastic_screen(20, 32, 1, C, E, truck=0)
        self.assertAlmostEqual(a["long_term_net_proxy_mm"], b["service_permanent_net_mm"])

    def test_loss_conversion(self):
        a = screen(20, 0.2, 1.5, 0.6, C, E, O)
        self.assertAlmostEqual(a["assumed_loss_kN"], 640)
        self.assertAlmostEqual(a["equivalent_strand_loss_MPa"], 640000 / 2400)
        self.assertAlmostEqual(a["effective_P_kN"], 2560)

    def test_component_sum(self):
        a = screen(20, 0.2, 1.5, 0.6, C, E, O)
        self.assertAlmostEqual(a["long_term_net_proxy_mm"],
                               a["elastic_permanent_net_mm"] +
                               a["creep_increment_pre_mm"] + a["creep_increment_post_mm"])

    def test_loss_increases_downward_movement(self):
        a = screen(20, 0.1, 1.5, 0.6, C, E, O)
        b = screen(20, 0.3, 1.5, 0.6, C, E, O)
        self.assertGreater(b["long_term_net_proxy_mm"], a["long_term_net_proxy_mm"])

    def test_invalid_inputs(self):
        for loss, pre, post in [(-0.1, 1, 1), (1, 1, 1), (0.2, -1, 1)]:
            with self.assertRaises(ValueError):
                screen(20, loss, pre, post, C, E, O)


if __name__ == "__main__":
    unittest.main()
