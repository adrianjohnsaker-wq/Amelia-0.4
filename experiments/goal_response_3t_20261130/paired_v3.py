import numpy as np, calib_tissue as ct
from verify_tissue2 import drive, ST
import verify_tissue2 as vt
def run(seed,stance,noise_seed,S):
    vt.S=S
    G,E=ct.build(seed); cr=np.random.default_rng(seed+7); nz=np.random.default_rng(noise_seed)
    V=E.copy(); out=[]
    for s in range(24):
        z=int(cr.integers(ct.N)); noise=nz.normal(size=(ct.K,ct.N))
        V=ct.substep(V,E,G,drive(stance,z),noise); E=E+0.05*(V-E); out.append(int(np.argmax(V)))
    return np.array(out)
def paired(nl,S,E_=120,R=2000):
    ct.NOISE=nl
    d=[]
    for e in range(E_):
        b=7000+e
        real=np.mean([np.mean(run(b,a,b+11,S)!=run(b,c,b+11,S)) for i,a in enumerate(ST) for c in ST[i+1:]])
        null=np.mean([np.mean(run(b,a,b+11,S)!=run(b,a,b+23,S)) for a in ST])
        d.append((real,null))
    d=np.array(d); diff=d[:,0]-d[:,1]
    rng=np.random.default_rng(20261130)
    boots=[diff[rng.integers(0,len(diff),len(diff))].mean() for _ in range(R)]
    lo,hi=np.percentile(boots,[2.5,97.5])
    return d[:,0].mean(), d[:,1].mean(), diff.mean(), lo, hi
for nl,S in [(0.35,0.6),(0.05,0.6),(0.05,0.3)]:
    r,n,dm,lo,hi=paired(nl,S)
    print(f"noise {nl} strength {S}: stance {r:.3f} noise-only {n:.3f} paired diff {dm:+.3f} [{lo:+.3f}, {hi:+.3f}] goal-bearing {lo>0}")
