import unittest
from trial_properties import inputs
from run_distribution import interpolate
import numpy as np

class PropertyTests(unittest.TestCase):
    def test_depth_changes_stiffness(self):
        a,b=inputs(1.2),inputs(1.8)
        self.assertGreater(b["ei_g"],a["ei_g"])
        self.assertGreater(b["gj_g"],a["gj_g"])

    def test_interpolation(self):
        grid=np.array([0.,1.,2.])
        values=np.array([[0.,1.],[2.,3.],[4.,5.]])
        actual=interpolate(grid,values,np.array([-1.,.5,2.,3.]))
        np.testing.assert_allclose(actual,[[0,0],[1,2],[4,5],[0,0]])

if __name__=="__main__":unittest.main()
