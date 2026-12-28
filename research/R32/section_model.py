"""R22 trial strain-compatibility functions, retained for R32 research screening. Units mm, MPa, N.
Source: research/R22/revisions/R22/compatibility.py.\n"""

def steel_stress(eps, fpu, ep=195000., yield_fraction=.90, rupture_strain=.035):
    """Illustrative bilinear law. Reject strain beyond the assumed rupture limit."""
    fpy=yield_fraction*fpu
    ey=fpy/ep
    if not (0<ey<rupture_strain and 0<=eps<=rupture_strain+1e-12):
        raise ValueError("Outside the trial strand material law")
    eps=min(eps,rupture_strain)
    if eps<=ey: return ep*eps
    return fpy+(fpu-fpy)*(eps-ey)/(rupture_strain-ey)

def concrete_resultant(c, eps_top, b, fc, eps0=.002):
    """Parabolic-plateau concrete law, slab only. Return C and depth of C."""
    if c<=0 or eps_top<=0: return 0.,0.
    # Integrate in y from the extreme compression fibre to the neutral axis.
    # Split at the transition to the plateau so Simpson is exact for each piece.
    split=c*max(0.,1-eps0/eps_top)
    def stress(y):
        e=eps_top*(1-y/c)
        r=min(1.,max(0.,e/eps0))
        return .85*fc*(2*r-r*r)
    force=moment=0.
    for a,z in ((0.,split),(split,c)):
        if z<=a: continue
        m=(a+z)/2
        for y,w in ((a,1),(m,4),(z,1)):
            f=stress(y)*b*(z-a)*w/6
            force+=f
            # y*stress is cubic on the parabolic segment.
            moment+=f*y
    return force, moment/force if force else 0.

def flexural_compatibility(aps, d, b, slab_t, fc, fpe, fpu,
                           eps_dec=.0002, eps_cu=.003, phi=.9, eps_pu=.035, ep=195000., yield_fraction=.90):
    """Bonded strand, slab-only nonlinear compression and bilinear trial steel.
    Checks concrete crushing and strand rupture as separate limiting conditions.
    """
    if min(aps,d,b,slab_t,fc,fpe,fpu,eps_cu,phi,eps_pu,ep,yield_fraction)<=0 or eps_dec<0:
        raise ValueError("Positive section and material inputs required")
    if fpe>=fpu or phi>1:
        return {"status":"invalid_material_inputs"}
    initial=fpe/ep+eps_dec
    if initial>=eps_pu: return {"status":"strain_outside_model"}
    # At this c the concrete reaches eps_cu at the same time as strand rupture.
    c_switch=eps_cu*d/(eps_pu-initial+eps_cu)
    hi=min(slab_t,d*(1-1e-10))
    def state(c,mode):
        if mode=="concrete_control":
            ec=eps_cu
            es=initial+ec*(d/c-1)
        else:
            es=eps_pu
            ec=(eps_pu-initial)*c/(d-c)
        fs=steel_stress(es,fpu,ep,yield_fraction,eps_pu)
        C,yc=concrete_resultant(c,ec,b,fc)
        return C-aps*fs,ec,es,fs,C,yc
    # If equilibrium needs a deeper block than the slab, stop.
    if c_switch>hi:
        mode="strand_rupture"
        upper=hi
    elif state(c_switch,"concrete_control")[0]>=0:
        mode="strand_rupture"
        upper=c_switch
    else:
        mode="concrete_control"
        upper=hi
    lower=c_switch if mode=="concrete_control" else 1e-9
    if state(upper,mode)[0]<0:
        return {"status":"compression_outside_slab_model"}
    for _ in range(90):
        mid=(lower+upper)/2
        if state(mid,mode)[0]>0: upper=mid
        else: lower=mid
    c=(lower+upper)/2
    residual,ec,es,fs,C,yc=state(c,mode)
    mn=aps*fs*(d-yc)/1e6
    return dict(status="solved_trial",failure_mode=mode,neutral_axis_mm=c,
                compression_centroid_mm=yc,top_concrete_strain=ec,strand_strain=es,
                fps_MPa=fs,force_residual_N=residual,Mn_kNm=mn,phi_Mn_kNm=phi*mn)
