"""GR3 verification (development): V2 and V3 corrected.
V2 (exact intervention on the response): same state and noise, cue vs no cue; share of steps where the response
(most depolarised cell) differs. Summed |dV| is invariant to the cued cell (the Laplacian conserves total voltage),
so it cannot distinguish stances; it is reported only as that invariant.
V3 (goal-bearing, paired): the same network and cue sequence for each stance on the same seed. Divergence = share of
steps where two stances' responses differ. Surrogate = the same comparison with the network of a different seed,
so pairing is broken. Goal-bearing if the real divergence exceeds the surrogate's 95th percentile."""
import numpy as np
from calib_tissue import build, substep, episode, N, K
S=0.6
ST=['attend','complement','avoid']
def drive(stance,z):
    I=np.zeros(N)
    if stance=='attend': I[z]=S
    elif stance=='complement': I[9-z]=S
    elif stance=='avoid': I[z]=-S
    return I
def v2(stance,E_=200):
    changed=[]
    for e in range(E_):
        G,E=build(9000+e); nr=np.random.default_rng(9000+e); V=E.copy()
        for s in range(24):
            z=int(nr.integers(N)); noise=nr.normal(size=(K,N))
            V1=substep(V,E,G,drive(stance,z),noise); V0=substep(V,E,G,np.zeros(N),noise)
            changed.append(int(np.argmax(V1))!=int(np.argmax(V0)))
            V=V1; E=E+0.05*(V-E)
    return float(np.mean(changed))
def responses(stance,seed):
    c,r=episode(seed,stance,S); return np.array(r)
def v3(E_=200):
    real=[];sur=[]
    for e in range(E_):
        for i,a in enumerate(ST):
            for b in ST[i+1:]:
                real.append(np.mean(responses(a,7000+e)!=responses(b,7000+e)))
                sur.append(np.mean(responses(a,7000+e)!=responses(b,7000+e+1000)))
    real=np.array(real); sur=np.array(sur)
    return real.mean(), sur.mean(), np.percentile(sur,95)
if __name__=='__main__':
    print("V2 share of steps where the cue changes the response:")
    for st in ST: print(f"  {st:11s} {v2(st):.3f}")
    r,m,p95=v3()
    print(f"V3 paired stance divergence {r:.3f}; unpaired-network surrogate mean {m:.3f}, 95th pct {p95:.3f}; goal-bearing: {r>p95}")
