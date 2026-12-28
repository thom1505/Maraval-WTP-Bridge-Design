import unittest
import numpy as np
from profile_screen import (ramp,rise_shape,groups,load_case,stage_stresses,stage_screen,
                            polynomial_extrema,screen)


class ProfileTests(unittest.TestCase):
    def test_transfer_ramp(self):
        np.testing.assert_allclose(ramp([0,.5,1,1.5,19,19.5,20],20,.5,1),
                                   [0,0,.5,1,.5,0,0])
        with self.assertRaises(ValueError):ramp([0],1,.5,1)
        with self.assertRaises(ValueError):ramp([-1],20,0,1)

    def test_profile_symmetry(self):
        x=np.array([0.,1.,5.,10.])
        for shape in ("straight","linear","parabolic","harped"):
            np.testing.assert_allclose(rise_shape(x,20,shape),rise_shape(20-x,20,shape))

    def test_group_resultant(self):
        x=np.array([2.,5.,10.])
        gs=list(groups(x,20,1.6,3600,"parabolic",.2,.9,.25,.5))
        self.assertAlmostEqual(sum(p[1] for p,y in gs),3600)
        centroid=sum(p[1]*y[1] for p,y in gs)/3600
        self.assertAlmostEqual(centroid,1.6-.17-.2*rise_shape(x,20,"parabolic")[1])

    def test_matches_r16_straight(self):
        c=load_case(1.2,3200)
        for f in (.1,.25,.5):
            r=screen(20,f,.35,c)
            vals,_=stage_stresses(np.array([20*f]),20,c,"straight",0,.9,0,0)
            for stage,fibre,v in vals:
                self.assertAlmostEqual(float(v[0]),r[f"{stage}_{fibre}_compression_MPa"],places=10)

    def test_cubic_extrema(self):
        # f(t) = t^3 - 1.5 t^2, minimum at t=1 on [0,1].
        low,t,high=polynomial_extrema(np.array([[0.],[0.],[-1.5],[1.]]))
        self.assertAlmostEqual(low[0],-.5)
        self.assertAlmostEqual(t[0],1.)
        # f(t) = t^2 - t, minimum at 1/2.
        low,t,high=polynomial_extrema(np.array([[0.],[-1.],[1.],[0.]]))
        self.assertAlmostEqual(low[0],-.25)
        self.assertAlmostEqual(t[0],.5)

    def test_extrema_against_dense_sampling(self):
        c=load_case(1.6,3600)
        x=np.linspace(0,12.5,12501)
        for shape in ("straight","linear","parabolic","harped"):
            for f,d in ((0,0),(.25,.5),(.5,1.)):
                rise=0 if shape=="straight" else .2
                vals,_=stage_stresses(x,25,c,shape,rise,.9,f,d)
                dense=max(0.,max(-float(v.min()) for _,_,v in vals))
                exact=stage_screen(25,c,shape,rise,.9,f,d)["transfer_wet_tension_MPa"]
                self.assertGreaterEqual(exact+1e-8,dense)
                self.assertLess(exact-dense,1e-4)


if __name__=="__main__":unittest.main()
