"""Exploratory, UNREGISTERED analysis of the rebuilt net-sink ledger (see README.md).  usage: analyse_netsink2.py RESULTS.json.xz [--out FILE]
Per seed, each supply schedule's value is the mean over its two mirrors.  Contrast = P2 - mean(P48, STABLE).  Net sink is per 1,000 agent actions (the denominator
that reproduces the reduced-data covariate structure; see VALIDATION.md); entries sum exactly to the total, so the entry contrasts decompose the total contrast.
Bootstrap over seed clusters (4,000 resamples, RNG from the SHA-256 of 'netsink2-v1').  Also the paper-style adjustment of the total contrast for the fission-birth contrast."""
import argparse, hashlib, json, lzma
import numpy as np
SCH = ('P2', 'P12', 'P48', 'STABLE')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('results'); ap.add_argument('--out'); a = ap.parse_args()
    rows = json.loads(lzma.decompress(open(a.results, 'rb').read())); n = len(rows)
    entries = sorted({k for r in rows for o in r['worlds'].values() for k in o['sink_per_1000_actions']})
    def val(r, sch, f):
        return np.mean([f(r['worlds'][f'{sch}_{m}']) for m in (0, 1)])
    cols = {'TOTAL': lambda o: o['net_sink_per_1000_actions'], 'TOTAL_per_1000_agent_time': lambda o: o['net_sink_per_1000'],
            'fission_births': lambda o: o['fission_births'], 'mean_positive_energy': lambda o: o['mean_positive_energy'], 'living': lambda o: o['living'],
            'actions': lambda o: o['actions']}
    for e in entries: cols['entry:' + e] = (lambda e: lambda o: o['sink_per_1000_actions'].get(e, 0.0))(e)
    V = {c: {s: np.array([val(r, s, f) for r in rows]) for s in SCH} for c, f in cols.items()}
    rng = np.random.default_rng(int.from_bytes(hashlib.sha256(b'netsink2-v1').digest()[:8], 'big')); idxs = [rng.integers(0, n, n) for _ in range(4000)]
    ci = lambda v: [float(np.percentile([v[i].mean() for i in idxs], 2.5)), float(np.percentile([v[i].mean() for i in idxs], 97.5))]
    out = {'seeds': n, 'schedule_means': {c: {s: float(V[c][s].mean()) for s in SCH} for c in cols}, 'contrast_P2_minus_mean_P48_STABLE': {}, 'correlations_across_worlds': {}}
    for c in cols:
        d = V[c]['P2'] - 0.5 * (V[c]['P48'] + V[c]['STABLE']); out['contrast_P2_minus_mean_P48_STABLE'][c] = dict(estimate=float(d.mean()), ci=ci(d))
    W = {c: np.concatenate([V[c][s] for s in SCH]) for c in cols}
    for c in ('fission_births', 'mean_positive_energy', 'living'):
        out['correlations_across_worlds'][c] = dict(per_1000_actions=float(np.corrcoef(W[c], W['TOTAL'])[0, 1]), per_1000_agent_time=float(np.corrcoef(W[c], W['TOTAL_per_1000_agent_time'])[0, 1]))
    d_tot = V['TOTAL']['P2'] - 0.5 * (V['TOTAL']['P48'] + V['TOTAL']['STABLE']); d_f = V['fission_births']['P2'] - 0.5 * (V['fission_births']['P48'] + V['fission_births']['STABLE'])
    Z = np.c_[np.ones(n), d_f]; b = np.linalg.lstsq(Z, d_tot, rcond=None)[0]
    bs = [np.linalg.lstsq(Z[i], d_tot[i], rcond=None)[0][0] for i in idxs]
    out['adjusted_for_fission_births'] = dict(intercept=float(b[0]), ci=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))], slope=float(b[1]))
    text = json.dumps(out, indent=1, sort_keys=True)
    if a.out: open(a.out, 'w').write(text + '\n')
    print(text) if not a.out else None

if __name__ == '__main__': main()
