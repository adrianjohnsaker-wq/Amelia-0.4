"""GR3T drift fit on TRAINING seeds (91,000,000+). Matches the calibration target (GR2 mean 0.0674) and reports the uncued order gap.
Not the test seeds (64,000,000+). Used to freeze STRENGTH and to set the order threshold for the new registration."""
import sys, numpy as np, calib_tissue as ct
ct.NOISE = 0.05
DRIFT = float(sys.argv[1]); E_ = int(sys.argv[2]) if len(sys.argv) > 2 else 150
def drive(stance, z, S):
    I = np.zeros(ct.N)
    if stance == 'attend': I[z] = S
    elif stance == 'complement': I[9 - z] = S
    elif stance == 'avoid': I[z] = -S
    return I
def episode(seed, stance, S, T=24):
    G, E = ct.build(seed); cr = np.random.default_rng(seed + 7); nz = np.random.default_rng(seed + 3)
    V = E.copy(); cues = []; resp = []
    for s in range(T):
        z = int(cr.integers(ct.N))
        V = ct.substep(V, E, G, drive(stance, z, S), nz.normal(size=(ct.K, ct.N)))
        E = E + DRIFT * (V - E); cues.append(z); resp.append(int(np.argmax(V)))
    return cues, resp
def calib(S, stance):
    C = []; R = []; P = []
    for e in range(E_):
        c, r = episode(91000000 + e, stance, S); prev = [0] + r[:-1]
        C += c[1:]; R += r[1:]; P += prev[1:]
    base = ct.cond_mi(C, R, P); sur = []
    for k in range(10):
        Cs = []
        for e in range(E_):
            c, _ = episode(91000000 + e, stance, S); Cs += list(np.roll(c, k * 5 + 3)[1:])
        sur.append(ct.cond_mi(Cs, R, P))
    return base - np.mean(sur)
def plugin_mi(a, b):
    n = len(a); j = {}; px = {}; py = {}
    for x, y in zip(a, b):
        j[(x, y)] = j.get((x, y), 0) + 1; px[x] = px.get(x, 0) + 1; py[y] = py.get(y, 0) + 1
    return sum((c / n) * np.log2((c / n) / ((px[x] / n) * (py[y] / n))) for (x, y), c in j.items())
def uncued_gap(n=E_, T=24):
    import tissue_source as TS
    TS.NOISE, TS.DRIFT = 0.05, DRIFT
    gaps = []
    for e in range(n):
        t = TS.Tissue(91000000 + e, e % 10)
        z = [t.advance(TS.injection('indifferent', None), False) for _ in range(T)]
        nulls = [plugin_mi(z[:-1], list(np.random.default_rng(k).permutation(z)[1:])) for k in range(20)]
        gaps.append(plugin_mi(z[:-1], z[1:]) - np.mean(nulls))
    g = np.array(gaps)
    return round(float(g.mean()), 4), round(float(g.std() / np.sqrt(n)), 4)
if __name__ == '__main__':
    for S in [float(x) for x in sys.argv[3].split(',')]:
        v = {s: calib(S, s) for s in ['attend', 'complement', 'avoid']}
        print(f"DRIFT {DRIFT} S {S:.2f} attend {v['attend']:+.4f} complement {v['complement']:+.4f} avoid {v['avoid']:+.4f} mean {np.mean(list(v.values())):+.4f}", flush=True)
    print("uncued order gap (bits, SE):", uncued_gap(), flush=True)
