import sys, numpy as np
sys.path.insert(0, '.')
import tissue_source as T

def plugin_mi(a, b):
    a = np.asarray(a); b = np.asarray(b)
    joint = {}
    for x, y in zip(a, b):
        joint[(x, y)] = joint.get((x, y), 0) + 1
    n = len(a); px = {}; py = {}
    for (x, y), c in joint.items():
        px[x] = px.get(x, 0) + c; py[y] = py.get(y, 0) + c
    mi = 0.0
    for (x, y), c in joint.items():
        mi += (c / n) * np.log2((c / n) / ((px[x] / n) * (py[y] / n)))
    return mi

def run_stream(seed, steps, cue_seq):
    tis = T.Tissue(seed, seed % 10)
    out = []
    for cue in cue_seq:
        out.append(tis.advance(T.injection('attend', cue), want_virtual=False))
    return out

def stats(noise, drift, strength, n_seeds=60, steps=24, seed0=400000):
    T.NOISE, T.DRIFT, T.STRENGTH = noise, drift, strength
    rng = np.random.default_rng(7)
    persist, distinct, mi_t, mi_s, ordgap = [], [], [], [], []
    for s in range(n_seeds):
        cues = rng.integers(0, 10, steps)
        z = run_stream(seed0 + s, steps, cues)
        persist.append(np.mean(np.array(z[1:]) == np.array(z[:-1])))
        distinct.append(len(set(z)))
        mi = plugin_mi(z[:-1], z[1:])
        mi_t.append(mi)
        mis = [plugin_mi(z[:-1], np.random.default_rng(k).permutation(z)[1:]) for k in range(20)]
        mi_s.append(np.mean(mis))
        ordgap.append(mi - np.mean(mis))
    return dict(persist=np.mean(persist), distinct=np.mean(distinct), mi_lag1=np.mean(mi_t), mi_null=np.mean(mi_s), order_gap=np.mean(ordgap), order_gap_se=np.std(ordgap)/np.sqrt(n_seeds))

if __name__ == '__main__':
    print('registered NOISE 0.05 DRIFT 0.05 S 0.42:', stats(0.05, 0.05, 0.42))
    print('NOISE 0.35 DRIFT 0.05 S 0.42:', stats(0.35, 0.05, 0.42))
    print('NOISE 0.05 DRIFT 0.0 S 0.42:', stats(0.05, 0.0, 0.42))
    print('NOISE 0.35 DRIFT 0.0 S 0.42:', stats(0.35, 0.0, 0.42))
