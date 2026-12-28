import unittest
import numpy as np
from grillage import Grillage,Y
from trial_properties import inputs


def model(n=12,L=20,transverse=1,torsion=1):
    p=inputs()
    return Grillage(L,n,**{k:p[k] for k in ("ei_g","gj_g","e_s","g_s","slab_t")},
                    transverse=transverse,torsion=torsion)


class GrillageTests(unittest.TestCase):
    def test_vertical_and_moment_equilibrium(self):
        m=model()
        x,y,P=7.4,2.1,100.
        f=m.point_load(x,y,P)
        u,r=m.solve(f)
        ry=np.tile(Y,2)
        self.assertAlmostEqual(float(r.sum()),P,places=6)
        self.assertAlmostEqual(float(r[:5].sum()*m.L),P*(m.L-x),places=5)
        self.assertAlmostEqual(float(r[5:].sum()*m.L),P*x,places=5)
        self.assertAlmostEqual(float(r@np.tile(Y[1:-1],2)),P*y,places=5)

    def test_total_midspan_moment(self):
        m=model()
        for x,y in ((2.3,-3.6),(10.,0.),(15.1,2.7)):
            u,_=m.solve(m.point_load(x,y,1))
            total=float((m.moment_rows()@u).sum())
            exact=min(x,10)*(20-max(x,10))/20
            self.assertAlmostEqual(total,exact,places=6)

    def test_mirror_symmetry(self):
        m=model()
        a,_=m.solve(m.point_load(10,2.1))
        b,_=m.solve(m.point_load(10,-2.1))
        np.testing.assert_allclose(m.moment_rows()@a,(m.moment_rows()@b)[::-1],atol=1e-7)

    def test_adjoint(self):
        m=model()
        f=m.point_load(7.1,1.2,3)
        u,_=m.solve(f)
        np.testing.assert_allclose(m.moment_rows()@u,f@m.adjoints(),atol=1e-7)

    def test_lane_equilibrium(self):
        m=model()
        z=m.adjoints()
        moments=m.lane_moments(z,1.05,10)
        self.assertAlmostEqual(float(moments.sum()),10*20**2/8,places=5)


if __name__=="__main__":
    unittest.main()
