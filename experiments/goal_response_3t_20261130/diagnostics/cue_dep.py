import numpy as np
import tissue_source as T
from order_diag import stats
def cue_share(noise, drift, strength, n=60, steps=24, seed0=400000):
    T.NOISE, T.DRIFT, T.STRENGTH = noise, drift, strength
    rng = np.random.default_rng(11); shares=[]; shares_st={}
    for s in range(n):
        cues = rng.integers(0, 10, steps)
        for stance in ('attend','complement','avoid'):
            a = T.Tissue(seed0+s, s%10); b = T.Tissue(seed0+s, s%10)
            za=[]; zb=[]
            for c in cues:
                za.append(a.advance(T.injection(stance, int(c)), False))
                zb.append(b.advance(T.injection('indifferent', None), False))
            shares_st.setdefault(stance, []).append(np.mean(np.array(za)!=np.array(zb)))
    return {k: round(float(np.mean(v)),3) for k,v in shares_st.items()}
for noise, drift, S in [(0.05,0.05,0.42),(0.05,0.2,0.42),(0.05,0.5,0.42),(0.05,0.5,0.25),(0.05,0.5,0.60)]:
    st = stats(noise, drift, S, n_seeds=60)
    print(f"noise {noise} drift {drift} S {S}: order_gap {st['order_gap']:+.4f} (se {st['order_gap_se']:.4f}) persist {st['persist']:.3f} | share of steps cue changes response", cue_share(noise, drift, S), flush=True)
