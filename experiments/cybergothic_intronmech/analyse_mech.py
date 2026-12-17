"""Analysis for INTRON-MECH-1 (see REGISTRATION.md).  numpy only.

Per eligible seed, survival of the recipient at 24 model-time units in six arms: {intact, ruptured, active} x {execute, suppress}.
Protection (percentage points) = survival(intact) - survival(ruptured or active) under each dangerous-opcode condition.
Co-primary (two-sided, Holm at 0.05):  X_ruptured = protection_execute - protection_suppress for ruptured;  X_active likewise.
"""
import argparse, json, lzma, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar'))
from analyse import rng_for, holm
B = 20000


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('results'); ap.add_argument('--out'); ap.add_argument('--label', default='intron-mech-1-v1')
    a = ap.parse_args()
    rows = json.loads(lzma.decompress(open(a.results, 'rb').read()))
    el = [r for r in rows if r['eligible']]
    n = len(el)
    arms = sorted(el[0]['arms'])
    S = {k: np.array([r['arms'][k]['survived'] for r in el], float) for k in arms}
    M = {k: np.array([r['arms'][k]['meltdown'] for r in el], float) for k in arms}
    Bi = {k: np.array([r['arms'][k]['births'] for r in el], float) for k in arms}
    stats = {
        'protection_execute_ruptured': lambda idx: 100 * (S['intact_execute'][idx] - S['ruptured_execute'][idx]).mean(),
        'protection_suppress_ruptured': lambda idx: 100 * (S['intact_suppress'][idx] - S['ruptured_suppress'][idx]).mean(),
        'protection_execute_active': lambda idx: 100 * (S['intact_execute'][idx] - S['active_execute'][idx]).mean(),
        'protection_suppress_active': lambda idx: 100 * (S['intact_suppress'][idx] - S['active_suppress'][idx]).mean(),
        'X_ruptured': lambda idx: 100 * ((S['intact_execute'] - S['ruptured_execute']) - (S['intact_suppress'] - S['ruptured_suppress']))[idx].mean(),
        'X_active': lambda idx: 100 * ((S['intact_execute'] - S['active_execute']) - (S['intact_suppress'] - S['active_suppress']))[idx].mean(),
        'suppression_effect_intact': lambda idx: 100 * (S['intact_suppress'][idx] - S['intact_execute'][idx]).mean(),
        'suppression_effect_ruptured': lambda idx: 100 * (S['ruptured_suppress'][idx] - S['ruptured_execute'][idx]).mean(),
        'suppression_effect_active': lambda idx: 100 * (S['active_suppress'][idx] - S['active_execute'][idx]).mean(),
        'births_ruptured_minus_intact_execute': lambda idx: (Bi['ruptured_execute'][idx] - Bi['intact_execute'][idx]).mean(),
        'births_ruptured_minus_intact_suppress': lambda idx: (Bi['ruptured_suppress'][idx] - Bi['intact_suppress'][idx]).mean(),
    }
    rng = rng_for(a.label)
    allidx = np.arange(n)
    boots = {k: np.empty(B) for k in stats}
    for b in range(B):
        idx = rng.integers(0, n, n)
        for k, f in stats.items(): boots[k][b] = f(idx)
    out = dict(eligible=n, screened=len(rows), seeds=[rows[0]['seed'], rows[-1]['seed']], contrasts={})
    for k, f in stats.items():
        d = boots[k]
        out['contrasts'][k] = dict(estimate=float(f(allidx)), ci=[float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))],
                                   ci975=[float(np.percentile(d, 1.25)), float(np.percentile(d, 98.75))],
                                   p=float(min(1., 2 * (min((d <= 0).sum(), (d >= 0).sum()) + 1) / (B + 1))))
    out['holm'] = holm({k: out['contrasts'][k]['p'] for k in ('X_ruptured', 'X_active')})
    out['arm_totals'] = {k: dict(survived=int(S[k].sum()), meltdown_deaths=int(M[k].sum()), births=int(Bi[k].sum()),
                                 dangerous_executed=int(sum(r['arms'][k]['dangerous_executed'] for r in el)),
                                 dangerous_suppressed=int(sum(r['arms'][k]['dangerous_suppressed'] for r in el))) for k in arms}
    for stop in ('ruptured', 'active'):
        pe, ps = out['contrasts'][f'protection_execute_{stop}']['estimate'], out['contrasts'][f'protection_suppress_{stop}']['estimate']
        out['share_removed_' + stop] = None if pe <= 0 else float(1 - ps / pe)
    text = json.dumps(out, indent=1, sort_keys=True)
    if a.out: open(a.out, 'w').write(text + '\n')
    else: print(text)

if __name__ == '__main__': main()
