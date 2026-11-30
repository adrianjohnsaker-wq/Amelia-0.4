"""Strength fit on FRESH training seeds (300000+), at the registered noise 0.05. Not used in any development check.
Target: the GR2 partner's development mean over the three cued stances at kappa_B 1.0 (0.0425, 0.0375, 0.1222; mean 0.0674)."""
import numpy as np, calib_tissue as ct
def drive(stance,z,S):
    I=np.zeros(ct.N)
    if stance=='attend': I[z]=S
    elif stance=='complement': I[9-z]=S
    elif stance=='avoid': I[z]=-S
    return I
ct.NOISE=0.05
def episode_fresh(seed,stance,S,T=24):
    G,E=ct.build(seed); cr=np.random.default_rng(seed+7); nz=np.random.default_rng(seed+3)
    V=E.copy(); cues=[]; resp=[]
    for s in range(T):
        z=int(cr.integers(ct.N))
        V=ct.substep(V,E,G,drive(stance,z,S),nz.normal(size=(ct.K,ct.N)))
        E=E+0.05*(V-E); cues.append(z); resp.append(int(np.argmax(V)))
    return cues,resp
def measure(S,stance,E_=150):
    C=[];R=[];P=[]
    for e in range(E_):
        c,r=episode_fresh(300000+e,stance,S); prev=[0]+r[:-1]
        C+=c[1:];R+=r[1:];P+=prev[1:]
    base=ct.cond_mi(C,R,P); sur=[]
    for k in range(10):
        Cs=[]
        for e in range(E_):
            c,_=episode_fresh(300000+e,stance,S); Cs+=list(np.roll(c,k*5+3)[1:])
        sur.append(ct.cond_mi(Cs,R,P))
    return base-np.mean(sur)
for S in [0.425,0.45]:
    v={s:measure(S,s) for s in ['attend','complement','avoid']}
    print(f"S={S:.2f} attend {v['attend']:+.4f} complement {v['complement']:+.4f} avoid {v['avoid']:+.4f} mean {np.mean(list(v.values())):+.4f}")
