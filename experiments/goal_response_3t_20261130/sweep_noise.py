import numpy as np, calib_tissue as ct
from verify_tissue2 import drive, S, ST
def run(seed,stance,noise_seed):
    G,E=ct.build(seed); cr=np.random.default_rng(seed+7); nz=np.random.default_rng(noise_seed)
    V=E.copy(); out=[]
    for s in range(24):
        z=int(cr.integers(ct.N)); noise=nz.normal(size=(ct.K,ct.N))
        V=ct.substep(V,E,G,drive(stance,z),noise); E=E+0.05*(V-E); out.append(int(np.argmax(V)))
    return np.array(out)
for nl in [0.35,0.15,0.05]:
    ct.NOISE=nl
    real=[];null=[]
    for e in range(120):
        b=7000+e
        for i,a in enumerate(ST):
            for c in ST[i+1:]: real.append(np.mean(run(b,a,b+11)!=run(b,c,b+11)))
            null.append(np.mean(run(b,a,b+11)!=run(b,a,b+23)))
    print(f"noise {nl:4.2f}: stance divergence {np.mean(real):.3f}  noise-only {np.mean(null):.3f}  noise 95th {np.percentile(null,95):.3f}  pass {np.mean(real)>np.percentile(null,95)}")
