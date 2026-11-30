import numpy as np
import tissue_source as T
from order_diag import plugin_mi
def uncued(noise, drift, n=60, steps=24, seed0=400000):
    T.NOISE, T.DRIFT = noise, drift
    gaps=[]; pers=[]; dist=[]
    for s in range(n):
        t = T.Tissue(seed0+s, s%10)
        z=[t.advance(T.injection('indifferent', None), False) for _ in range(steps)]
        mi=plugin_mi(z[:-1], z[1:]); nulls=[plugin_mi(z[:-1], np.random.default_rng(k).permutation(z)[1:]) for k in range(20)]
        gaps.append(mi-np.mean(nulls)); pers.append(np.mean(np.array(z[1:])==np.array(z[:-1]))); dist.append(len(set(z)))
    return round(float(np.mean(gaps)),4), round(float(np.std(gaps)/np.sqrt(n)),4), round(float(np.mean(pers)),3), round(float(np.mean(dist)),2)
for noise,drift in [(0.05,0.05),(0.05,0.2),(0.05,0.5),(0.2,0.5)]:
    print("uncued twin noise",noise,"drift",drift,"(gap, se, persist, zones):",uncued(noise,drift), flush=True)
