"""Trial orthogonal grillage in kN and m. DOFs at each node are w, dw/dx, dw/dy.

Positive w is down. This idealised elastic grid is not a site-validated model.
"""
import math
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu
from numpy.polynomial.legendre import leggauss

Y=np.array([-3.75,-3.,-1.5,0.,1.5,3.,3.75])
GIRDER_Y=Y[1:-1]
WHEEL_SPACING=1.8288
LANE_WIDTH=3.048


def bending(ei,h):
    return ei/h**3*np.array([[12,6*h,-12,6*h],[6*h,4*h*h,-6*h,2*h*h],
                              [-12,-6*h,12,-6*h],[6*h,2*h*h,-6*h,4*h*h]])


def hermite(t,h):
    return np.array([1-3*t*t+2*t**3,h*(t-2*t*t+t**3),3*t*t-2*t**3,h*(-t*t+t**3)])


def rectangle_j(a,b):
    a,b=max(a,b),min(a,b)
    return a*b**3*(1/3-.21*b/a*(1-b**4/(12*a**4)))


class Grillage:
    def __init__(self,length,n,ei_g,gj_g,e_s,g_s,slab_t,transverse=1.,torsion=1.):
        if length<=0 or n<2 or n%2 or min(ei_g,gj_g,e_s,g_s,slab_t,transverse,torsion)<=0:
            raise ValueError("Positive stiffnesses and an even mesh count required")
        self.L,self.n,self.h=length,n,length/n
        self.ei_g=ei_g
        self.ny=len(Y)
        self.ndof=(n+1)*self.ny*3
        rows=[];cols=[];vals=[]
        def add(ix,k):
            rows.extend(np.repeat(ix,len(ix)));cols.extend(np.tile(ix,len(ix)));vals.extend(k.ravel())
        def tors(ix,gj,h):
            add(ix,gj/h*np.array([[1.,-1.],[-1.,1.]]))
        self.long_k=bending(ei_g,self.h)
        for i in range(n):
            for j in range(1,6):
                add(self.bend_ix(i,j,1,0),self.long_k)
                tors([self.dof(i,j,2),self.dof(i+1,j,2)],gj_g*torsion,self.h)
        for i in range(n+1):
            tributary=self.h*(.5 if i in (0,n) else 1.)
            ei=e_s*tributary*slab_t**3/12*transverse
            gj=g_s*tributary*slab_t**3/3*torsion
            for j in range(self.ny-1):
                h=Y[j+1]-Y[j]
                add(self.bend_ix(i,j,0,1,transverse=True),bending(ei,h))
                tors([self.dof(i,j,1),self.dof(i,j+1,1)],gj,h)
        self.K=coo_matrix((vals,(rows,cols)),shape=(self.ndof,self.ndof)).tocsc()
        self.fixed=np.array([self.dof(i,j,0) for i in (0,n) for j in range(1,6)])
        self.free=np.setdiff1d(np.arange(self.ndof),self.fixed)
        self.lu=splu(self.K[self.free,:][:,self.free].tocsc())

    def dof(self,i,j,d):
        return 3*(i*self.ny+j)+d

    def bend_ix(self,i,j,di,dj,transverse=False):
        # x member uses w,wx. y member uses w,wy.
        r=2 if transverse else 1
        return np.array([self.dof(i,j,0),self.dof(i,j,r),
                         self.dof(i+di,j+dj,0),self.dof(i+di,j+dj,r)])

    def point_load(self,x,y,p=1.):
        if not -1e-10<=x<=self.L+1e-10 or not Y[0]-1e-10<=y<=Y[-1]+1e-10:
            raise ValueError("Load outside deck")
        x=min(self.L,max(0.,x));y=min(Y[-1],max(Y[0],y))
        i=min(self.n-1,int(x/self.h));tx=(x-i*self.h)/self.h
        j=min(self.ny-2,max(0,int(np.searchsorted(Y,y,side="right")-1)))
        hy=Y[j+1]-Y[j];ty=(y-Y[j])/hy
        f=np.zeros(self.ndof)
        # Linear interpolation in x, Hermite interpolation in y.
        v=hermite(ty,hy)*p
        for k,weight in ((i,1-tx),(i+1,tx)):
            ix=self.bend_ix(k,j,0,1,transverse=True)
            f[ix]+=weight*v
        return f

    def solve(self,f):
        u=np.zeros(self.ndof)
        u[self.free]=self.lu.solve(f[self.free])
        residual=self.K@u-f
        return u,-residual[self.fixed]  # upward reactions

    def moment_rows(self):
        """Average longitudinal member end moments at the middle station."""
        mid=self.n//2
        C=np.zeros((5,self.ndof))
        for g,j in enumerate(range(1,6)):
            C[g,self.bend_ix(mid-1,j,1,0)]+=-self.long_k[3,:]/2
            C[g,self.bend_ix(mid,j,1,0)]+=self.long_k[1,:]/2
        return C

    def adjoints(self):
        C=self.moment_rows()
        z=np.zeros((self.ndof,5))
        z[self.free,:]=self.lu.solve(C[:,self.free].T,trans="T")
        return z

    def wheel_influence(self,z,center):
        """Midspan girder moments per unit total axle load at each x node."""
        return np.array([self.point_load(i*self.h,center-WHEEL_SPACING/2,.5)@z +
                         self.point_load(i*self.h,center+WHEEL_SPACING/2,.5)@z
                         for i in range(self.n+1)])

    def lane_moments(self,z,center,q):
        """Uniform lane load, trapezoidal longitudinal integration."""
        gy,gw=leggauss(3)
        lo,hi=center-LANE_WIDTH/2,center+LANE_WIDTH/2
        breaks=sorted(set([lo,hi]+[v for v in Y if lo<v<hi]))
        f=np.zeros(self.ndof)
        for a,b in zip(breaks,breaks[1:]):
            for xi,wi in zip(gy,gw):
                y=(a+b)/2+xi*(b-a)/2
                for i in range(self.n+1):
                    dx=self.h*(.5 if i in (0,self.n) else 1.)
                    f+=self.point_load(i*self.h,y,q*dx*(b-a)/2*wi/LANE_WIDTH)
        return f@z
