import unittest
from hydraulic_screen import rectangle,clearance,calculate,scenario_peaks

class HydraulicTests(unittest.TestCase):
    def test_continuity(self):
        r=rectangle(100,10,2,0,0)
        self.assertAlmostEqual(r['area_m2'],20)
        self.assertAlmostEqual(r['velocity_m_s'],5)

    def test_projection_and_blockage(self):
        r=rectangle(100,10,2,0,.2)
        self.assertAlmostEqual(r['net_width_m'],8)
        self.assertGreater(rectangle(100,10,2,30,0)['velocity_m_s'],5)

    def test_critical_energy(self):
        r=rectangle(100,10,2,0,0)
        self.assertAlmostEqual(r['min_specific_energy_m'],1.5*r['critical_depth_m'])

    def test_invalid_inputs(self):
        for args in [(0,10,2,0,0),(100,10,0,0,0),(100,10,2,90,0),(100,10,2,0,1)]:
            with self.assertRaises(ValueError): rectangle(*args)

    def test_clearance_datum(self):
        d=dict(deck_structural_top_m=20,water_surface_m=17,structural_depth_m=1.4,
               required_freeboard_m=1,deck_datum='A',water_datum='A')
        r=clearance(d)
        self.assertAlmostEqual(r['margin_m'],.6)
        self.assertAlmostEqual(r['required_structural_top_m'],19.4)
        d['water_datum']='B'
        self.assertEqual(clearance(d)['status'],'datum_mismatch')
        d['water_datum']=''
        self.assertEqual(clearance(d)['status'],'incomplete')

    def test_grid(self):
        self.assertEqual(len(scenario_peaks()),3)
        self.assertEqual(len(calculate()),216)

if __name__=='__main__': unittest.main()
