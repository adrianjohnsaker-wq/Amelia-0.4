"""Exploratory accounting check on the public reduced LIFETIME-6 wiring data (64 seeds x 3 graphs x 4 supply schedules x 2 mirrors).
Question: is 'fast reversal of supply raises the modelled net sink rate' separable from 'fast reversal lowers fission births'?
UNREGISTERED.  Reads wiring_reduced.json; numpy only; bootstrap over seed clusters (4,000 resamples, RNG seeded from a fixed label).
This is an accounting decomposition by covariate, not a decomposition by ledger entry (that needs the LIFETIME-5 accounting module, which is not in this repository)."""
import collections, hashlib, json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(HERE, 'wiring_reduced.json')))
GRAPHS = ('canonical_closed', 'random_closed', 'random_open')
rng = np.random.default_rng(int.from_bytes(hashlib.sha256(b'netsink-decomposition-v1').digest()[:8], 'big'))
out = {'seeds': len(data), 'graphs': {}}
for g in GRAPHS:
    cells = collections.defaultdict(list); W = []
    for r in data:
        for k, v in r[g].items():
            sched = k.rsplit('_', 1)[0]
            cells[(r['seed'], sched)].append((v['net_sink_rate_per_1000_agent_time'], v['fission_births'], v['living_at_horizon'], v['mean_positive_energy']))
            W.append((v['net_sink_rate_per_1000_agent_time'], v['fission_births'], v['living_at_horizon'], v['mean_positive_energy']))
    W = np.array(W)
    corr = dict(zip(('fission_births', 'living_at_horizon', 'mean_positive_energy'), np.round(np.corrcoef(W.T)[0, 1:], 3).tolist()))
    seeds = sorted({k[0] for k in cells})
    m = lambda s, sc, i: np.mean([v[i] for v in cells[(s, sc)]])
    contrast = lambda i: np.array([m(s, 'P2', i) - 0.5 * (m(s, 'P48', i) + m(s, 'STABLE', i)) for s in seeds])
    dn, df, dl, de = contrast(0), contrast(1), contrast(2), contrast(3)
    designs = {'raw': np.ones((len(seeds), 1)), 'adj_fission': np.c_[np.ones(len(seeds)), df],
               'adj_fission_energy': np.c_[np.ones(len(seeds)), df, de], 'adj_fission_energy_living': np.c_[np.ones(len(seeds)), df, de, dl]}
    res = {}
    idxs = [rng.integers(0, len(seeds), len(seeds)) for _ in range(4000)]
    for name, Z in designs.items():
        b = np.linalg.lstsq(Z, dn, rcond=None)[0]
        bs = [np.linalg.lstsq(Z[i], dn[i], rcond=None)[0][0] for i in idxs]
        res[name] = {'P2_minus_mean_P48_STABLE_net_sink': float(b[0]), 'ci': [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
                     'coefficients': [float(x) for x in b[1:]]}
    out['graphs'][g] = {'worlds': len(W), 'corr_with_net_sink': corr, 'mean_P2_minus_others': {'net_sink': float(dn.mean()), 'fission_births': float(df.mean()),
                        'mean_positive_energy': float(de.mean()), 'living_at_horizon': float(dl.mean())}, 'adjustment': res}
print(json.dumps(out, indent=1, sort_keys=True))
open(os.path.join(HERE, 'decompose_output.json'), 'w').write(json.dumps(out, indent=1, sort_keys=True) + '\n')
