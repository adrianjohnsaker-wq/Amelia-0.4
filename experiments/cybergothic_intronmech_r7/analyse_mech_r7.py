"""Analysis for INTRON-MECH-2 (see REGISTRATION.md).  numpy only.
usage: analyse_mech_r7.py HYBRID_RESULTS CANONICAL_RESULTS [--out FILE]
Protection P = survival(natural graft) - survival(forced-active), percentage points, at 48 time units, with dangerous opcodes executed (P_exec) or suppressed (P_supp).
Claims (two-sided, Holm step-down at 0.05 over four):
  P_hybrid, P_canonical   protection with dangerous opcodes executed (P_exec): the silent-code effect, re-measured in this design on each topology
  X_hybrid, X_canonical   X = P_exec - P_supp: how much of that protection is carried through the founder's heat-raising opcodes"""
import argparse, json, lzma, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar'))
from analyse import rng_for, holm
B = 20000


def one(path, label):
    rows = [r for r in json.loads(lzma.decompress(open(path, 'rb').read())) if r['eligible']]
    n = len(rows)
    S = {k: np.array([r['arms'][k]['survived'] for r in rows], float) for k in rows[0]['arms']}
    M = {k: np.array([r['arms'][k]['meltdown'] for r in rows], float) for k in rows[0]['arms']}
    P_e = S['natural_execute'] - S['active_execute']; P_s = S['natural_suppress'] - S['active_suppress']
    stats = {'protection_execute': P_e, 'protection_suppress': P_s, 'X': P_e - P_s,
             'suppression_effect_natural': S['natural_suppress'] - S['natural_execute'],
             'suppression_effect_active': S['active_suppress'] - S['active_execute']}
    rng = rng_for('intron-mech-2-v1:' + label)
    idxs = [rng.integers(0, n, n) for _ in range(B)]
    out = dict(eligible=n, contrasts={})
    for k, v in stats.items():
        d = np.array([100 * v[i].mean() for i in idxs])
        out['contrasts'][k] = dict(estimate=float(100 * v.mean()), ci=[float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))],
                                   p=float(min(1., 2 * (min((d <= 0).sum(), (d >= 0).sum()) + 1) / (B + 1))))
    out['arm_totals'] = {k: dict(survived=int(S[k].sum()), meltdown_deaths=int(M[k].sum()),
                                 dangerous_executed=int(sum(r['arms'][k]['dangerous_executed'] for r in rows)),
                                 dangerous_suppressed=int(sum(r['arms'][k]['dangerous_suppressed'] for r in rows))) for k in S}
    pe, ps = out['contrasts']['protection_execute']['estimate'], out['contrasts']['protection_suppress']['estimate']
    out['share_removed'] = None if pe <= 0 else float(1 - ps / pe)
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('hybrid'); ap.add_argument('canonical'); ap.add_argument('--out')
    a = ap.parse_args()
    out = {'hybrid': one(a.hybrid, 'hybrid'), 'canonical': one(a.canonical, 'canonical')}
    out['holm'] = holm({'P_hybrid': out['hybrid']['contrasts']['protection_execute']['p'], 'P_canonical': out['canonical']['contrasts']['protection_execute']['p'],
                        'X_hybrid': out['hybrid']['contrasts']['X']['p'], 'X_canonical': out['canonical']['contrasts']['X']['p']})
    text = json.dumps(out, indent=1, sort_keys=True)
    if a.out: open(a.out, 'w').write(text + '\n')
    else: print(text)

if __name__ == '__main__': main()
