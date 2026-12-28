import unittest
from design_screen import calculate, trial_inputs
from section_model import concrete_resultant, flexural_compatibility, steel_stress

class ConceptTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=calculate()

    def test_grid_and_equilibrium(self):
        self.assertEqual(len(self.rows),9)
        for r in self.rows:
            self.assertEqual(r['flexure_status'],'solved_trial')
            self.assertLess(abs(r['force_residual_N']),1e-5)
            self.assertGreater(r['model_phi_Mn_kNm'],0)

    def test_section_inputs(self):
        c=trial_inputs()
        self.assertAlmostEqual(c['slab_trial_effective_width_m'],1.2)
        self.assertAlmostEqual(c['wet_slab_kN_per_m'],5.76)
        self.assertAlmostEqual(c['girder_self_weight_kN_per_m'],11.25)

    def test_material_arithmetic(self):
        C,y=concrete_resultant(100,.002,1200,35)
        self.assertAlmostEqual(C,.85*35*1200*100*2/3)
        self.assertAlmostEqual(y,37.5)
        self.assertAlmostEqual(steel_stress(.002,1860),390)

    def test_invalid_material(self):
        r=flexural_compatibility(2400,1230,1200,200,35,1900,1860)
        self.assertEqual(r['status'],'invalid_material_inputs')

    def test_demand_trend(self):
        for share in (.35,.45,.55):
            vals=[r['trial_midspan_Mu_kNm'] for r in self.rows if r['assumed_live_share']==share]
            self.assertEqual(vals,sorted(vals))

if __name__=='__main__': unittest.main()
