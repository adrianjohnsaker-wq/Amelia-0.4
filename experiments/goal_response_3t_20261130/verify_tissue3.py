"""V3 (goal-bearing), noise-matched null: network and cue sequence fixed per seed.
Real: divergence between two stances, same noise. Null: divergence of the same stance under two independent noise
draws (same network, same cues). Goal-bearing if the real stance divergence exceeds the noise null's 95th percentile."""
import numpy as np
from calib_tissue import build, substep, N, K
from verify_tissue2 import drive, S, ST
def run(seed,stance,noise_seed):
    G,E=build(seed); cr=np.random.default_rng(seed+7); nz=np.random.default_rng(noise_seed)
    V=E.copy(); out=[]
    for s in range(24):
        z=int(cr.integers(N)); noise=nz.normal(size=(K,N))
        V=substep(V,E,G,drive(stance,z),noise); E=E+0.05*(V-E)
        out.append(int(np.argmax(V)))
    return np.array(out)
real=[];null=[]
for e in range(200):
    base=7000+e
    for i,a in enumerate(ST):
        for b in ST[i+1:]:
            real.append(np.mean(run(base,a,base+11)!=run(base,b,base+11)))
        null.append(np.mean(run(base,a,base+11)!=run(base,a,base+23)))
real=np.array(real); null=np.array(null)
print(f"stance divergence (same noise) {real.mean():.3f}; noise-only divergence within a stance {null.mean():.3f}; 95th pct of noise null {np.percentile(null,95):.3f}")
print("goal-bearing (real mean above noise 95th pct):", real.mean()>np.percentile(null,95))
