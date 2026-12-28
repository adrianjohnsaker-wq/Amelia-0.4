"""Analysis for ECON-RET (see REGISTRATION.md).  Seed-cluster bootstrap, 20,000 resamples (one resampling for all contrasts); label econ-ret-v1-<topology>.  All at 240 units; outcomes: living hosts (L) and founder-lineage entropy in nats (E).
Holm step-down at 0.05 over 22 claims, within each topology, two-sided:
  A (silence x return, tail ecology): A1 sil_on - sil_cut (E, L); A2 act_on - act_cut (E, L); A3 interaction (sil_on - sil_cut) - (act_on - act_cut) (E, L); A4 sil_on - act_on (L); A5 sil_cut - act_cut (L)
  B (residue or noise, bare ecology): B1 random - natural; B2 scramble - natural; B3 living - natural; B4 same_fb - foreign_fb; B5 same_fb - natural; B6 foreign_fb - natural; B7 random - cut  (each E and L)
Interval claims (not Holm-tested), met if the 95% interval lies inside +-5 hosts and +-0.15 nats: A3 (additivity), B1, B2, B3, B4.
Secondary, untested: cut - natural (BASE-1's anchor), extinct share by arm, reinjections per world, share spliced into the dead agent's lineage, arm means."""
import argparse, json, lzma, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar'))
from analyse import rng_for, holm
B = 20000
ARMS = ('sil_on', 'sil_cut', 'act_on', 'act_cut', 'natural', 'cut', 'random', 'scramble', 'living', 'same_fb', 'foreign_fb')
PAIRS_B = {'B1_random_natural': ('random', 'natural'), 'B2_scramble_natural': ('scramble', 'natural'), 'B3_living_natural': ('living', 'natural'), 'B4_same_foreign': ('same_fb', 'foreign_fb'),
           'B5_same_natural': ('same_fb', 'natural'), 'B6_foreign_natural': ('foreign_fb', 'natural'), 'B7_random_cut': ('random', 'cut')}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('results'); ap.add_argument('--out'); ap.add_argument('--label', required=True); a = ap.parse_args()
    rows = json.loads(lzma.decompress(open(a.results, 'rb').read())); n = len(rows)
    X = lambda arm, k, t='240': np.array([r['arms'][arm][t][k] for r in rows], float)
    R = lambda arm, k: np.array([(r['arms'][arm]['ret'][k] if r['arms'][arm]['ret'][k] is not None else np.nan) for r in rows], float)
    holm_stats = {}
    for k, m in (('E', 'entropy'), ('L', 'living')):
        ret_s = X('sil_on', m) - X('sil_cut', m); ret_a = X('act_on', m) - X('act_cut', m)
        holm_stats['A1_return_silent_' + k] = ret_s; holm_stats['A2_return_active_' + k] = ret_a; holm_stats['A3_interaction_' + k] = ret_s - ret_a
        for name, (p, q) in PAIRS_B.items(): holm_stats[name + '_' + k] = X(p, m) - X(q, m)
    holm_stats['A4_silence_with_return_L'] = X('sil_on', 'living') - X('act_on', 'living'); holm_stats['A5_silence_without_return_L'] = X('sil_cut', 'living') - X('act_cut', 'living')
    other = {'cut_minus_natural_L': X('cut', 'living') - X('natural', 'living'), 'cut_minus_natural_E': X('cut', 'entropy') - X('natural', 'entropy')}
    for arm in ARMS:
        other[arm + '_extinct'] = (X(arm, 'living') == 0).astype(float); other[arm + '_reinjections'] = R(arm, 'reinjections')
        if arm in ('natural', 'random', 'scramble', 'living', 'same_fb', 'foreign_fb'): other[arm + '_same_share'] = R(arm, 'same_share')
    rng = rng_for(a.label); idxs = [rng.integers(0, n, n) for _ in range(B)]
    out = dict(seeds=n, contrasts={}, arm_means={})
    for k, v in {**holm_stats, **other}.items():
        d = np.array([np.nanmean(v[i]) for i in idxs]); lo, hi = float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))
        out['contrasts'][k] = dict(estimate=float(np.nanmean(v)), ci=[lo, hi], p=float(min(1., 2 * (min((d <= 0).sum(), (d >= 0).sum()) + 1) / (B + 1))))
    for name in ('A3_interaction', 'B1_random_natural', 'B2_scramble_natural', 'B3_living_natural', 'B4_same_foreign'):
        c = out['contrasts']; c[name + '_L']['inside_pm5'] = bool(c[name + '_L']['ci'][0] > -5 and c[name + '_L']['ci'][1] < 5); c[name + '_E']['inside_pm015'] = bool(c[name + '_E']['ci'][0] > -.15 and c[name + '_E']['ci'][1] < .15)
    for arm in ARMS:
        m = {t: {k: float(X(arm, k, t).mean()) for k in ('living', 'lineages', 'entropy', 'births', 'meltdowns', 'failed_prophecy', 'reinjected', 'corpses')} for t in ('60', '120', '180', '240')}
        m['extinct_by_240'] = int((X(arm, 'living') == 0).sum()); m['reinjections'] = float(R(arm, 'reinjections').mean())
        ss = R(arm, 'same_share'); m['same_share'] = None if np.all(np.isnan(ss)) else float(np.nanmean(ss))
        out['arm_means'][arm] = m
    out['holm'] = holm({k: out['contrasts'][k]['p'] for k in holm_stats})
    text = json.dumps(out, indent=1, sort_keys=True)
    if a.out: open(a.out, 'w').write(text + '\n')
    else: print(text)

if __name__ == '__main__': main()
