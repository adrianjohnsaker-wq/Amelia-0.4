"""CYBERANIMA-1 run 4, Gate 1: synthetic control of the focus-following measure (SPEC_RUN4.md section 5). Seeds 92000 + r.
Partner: Poisson(25) events per interval, uniform zone and focus. Recipient: with probability q, its focus is the partner's last
focus in the same zone during the previous interval (if any); otherwise uniform. Conditions q = 0 and q = 0.01, 24 replicates."""
import json, os
import numpy as np
from runb4_lib import last_focus_matrix, corrected, summarise, K

HERE = os.path.dirname(os.path.abspath(__file__))
REPS = 24
Q_BUILT = 0.01


def partner(rng):
    counts = rng.poisson(25, K)
    k = np.repeat(np.arange(K), counts)
    z = rng.integers(0, 10, len(k))
    f = rng.integers(0, 3, len(k))
    return k, z, f


def recipient(rng, Pk, Pz, Pf, q):
    L = last_focus_matrix(Pk, Pz, Pf)
    counts = rng.poisson(25, K)
    k = np.repeat(np.arange(K), counts)
    z = rng.integers(0, 10, len(k))
    f = rng.integers(0, 3, len(k))
    u = rng.random(len(k))
    for i in range(len(k)):
        if k[i] >= 1 and u[i] < q and L[k[i] - 1, z[i]] >= 0:
            f[i] = L[k[i] - 1, z[i]]
    return k, z, f


if __name__ == '__main__':
    rng0 = np.random.default_rng(92000)
    P = [partner(np.random.default_rng(92000 + r)) for r in range(REPS)]
    Ls = [last_focus_matrix(*p) for p in P]
    out = {'label': 'GATE 1 (synthetic control), SPEC_RUN4 section 5', 'conditions': {}}
    for q in (0.0, Q_BUILT):
        Rr = [recipient(np.random.default_rng(93000 + r + int(q * 100000)), *P[r], q) for r in range(REPS)]
        C = [corrected(Rr[r], Ls, r)['corrected'] for r in range(REPS)]
        out['conditions'][str(q)] = {'summary': summarise(C), 'C': C}
    null = out['conditions']['0.0']['summary']
    built = out['conditions'][str(Q_BUILT)]['summary']
    gate = {'null_abs_mean_below_0.001': abs(null['mean']) < 0.001,
            'built_mean_in_0.004_0.009': 0.004 <= built['mean'] <= 0.009,
            'built_t_above_4': built['t'] > 4}
    out['gate1_pass'] = bool(all(gate.values()))
    out['gate1_criteria'] = gate
    with open(os.path.join(HERE, 'gate1_b4.json'), 'w') as f:
        json.dump(out, f, indent=1)
    print(json.dumps({'null': {k: round(v, 6) for k, v in null.items()}, 'built': {k: round(v, 6) for k, v in built.items()},
                      'criteria': gate, 'gate1_pass': out['gate1_pass']}, indent=1))
