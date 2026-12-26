"""Analysis for BASE-4 (see REGISTRATION.md).  Seed-cluster bootstrap, 20,000 resamples (one resampling for all contrasts); label base-4-v1-<topology>.  All at 240 units.
Holm step-down at 0.05 over twelve, two-sided: for each pair, founder-lineage entropy (E) and living hosts (L):
  A smooth - rand1      (spatial lumpiness: all hosts against one, same share)         B burst_all - smooth  (temporal lumpiness, spread over all)
  C burst_one - rand1   (temporal lumpiness, one recipient)                              D poor1 - rand1      (flattening the differences of energy against random)
  E rich1 - rand1       (steepening them against random)                                 F poor1 - rich1      (flattening against steepening)
Interval claims (not Holm-tested): 'the engine responds to the sum and not the intensity' for A, B and C if the 95% intervals lie inside +-5 hosts and +-0.15 nats.
Secondary, untested: each arm minus heatnone; energy delivered; spread of energy across hosts (standard deviation, maximum) at 240; extinct share; hosts gained per 100 energy units delivered, from arm means."""
import argparse, json, lzma, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar'))
from analyse import rng_for, holm
B = 20000; ARMS = ('natural', 'heatnone', 'smooth', 'rand1', 'poor1', 'rich1', 'burst_all', 'burst_one')
PAIRS = {'A_smooth_rand1': ('smooth', 'rand1'), 'B_burst_all_smooth': ('burst_all', 'smooth'), 'C_burst_one_rand1': ('burst_one', 'rand1'),
         'D_poor1_rand1': ('poor1', 'rand1'), 'E_rich1_rand1': ('rich1', 'rand1'), 'F_poor1_rich1': ('poor1', 'rich1')}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('results'); ap.add_argument('--out'); ap.add_argument('--label', required=True); a = ap.parse_args()
    rows = json.loads(lzma.decompress(open(a.results, 'rb').read())); n = len(rows)
    X = lambda arm, k, t='240': np.array([r['arms'][arm][t][k] for r in rows], float)
    F = lambda arm, k: np.array([r['arms'][arm]['flow'][k] for r in rows], float)
    holm_stats = {}
    for name, (p, q) in PAIRS.items():
        holm_stats[name + '_E'] = X(p, 'entropy') - X(q, 'entropy'); holm_stats[name + '_L'] = X(p, 'living') - X(q, 'living')
    other = {}
    for arm in ARMS:
        if arm != 'heatnone':
            other[arm + '_minus_heatnone_L'] = X(arm, 'living') - X('heatnone', 'living'); other[arm + '_minus_heatnone_E'] = X(arm, 'entropy') - X('heatnone', 'entropy')
        other[arm + '_energy_sd'] = X(arm, 'energy_sd'); other[arm + '_energy_max'] = X(arm, 'energy_max'); other[arm + '_delivered'] = F(arm, 'dispersed')
        other[arm + '_extinct'] = (X(arm, 'living') == 0).astype(float)
    rng = rng_for(a.label); idxs = [rng.integers(0, n, n) for _ in range(B)]
    out = dict(seeds=n, contrasts={}, arm_means={})
    for k, v in {**holm_stats, **other}.items():
        d = np.array([v[i].mean() for i in idxs]); lo, hi = float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))
        out['contrasts'][k] = dict(estimate=float(v.mean()), ci=[lo, hi], p=float(min(1., 2 * (min((d <= 0).sum(), (d >= 0).sum()) + 1) / (B + 1))))
    for name in ('A_smooth_rand1', 'B_burst_all_smooth', 'C_burst_one_rand1'):
        c = out['contrasts']; c[name + '_L']['inside_pm5'] = bool(c[name + '_L']['ci'][0] > -5 and c[name + '_L']['ci'][1] < 5); c[name + '_E']['inside_pm015'] = bool(c[name + '_E']['ci'][0] > -.15 and c[name + '_E']['ci'][1] < .15)
    base = X('heatnone', 'living').mean()
    for arm in ARMS:
        m = {t: {k: float(X(arm, k, t).mean()) for k in ('living', 'lineages', 'entropy', 'energy', 'heat', 'energy_sd', 'energy_max')} for t in ('60', '120', '180', '240')}
        m['flow'] = {k: float(F(arm, k).mean()) for k in ('released', 'dispersed', 'events', 'largest_event', 'meltdown_deaths')}
        m['extinct_by_240'] = int((X(arm, 'living') == 0).sum())
        m['hosts_per_100_energy'] = float(100 * (X(arm, 'living').mean() - base) / m['flow']['dispersed']) if m['flow']['dispersed'] > 0 else None
        out['arm_means'][arm] = m
    out['holm'] = holm({k: out['contrasts'][k]['p'] for k in holm_stats})
    text = json.dumps(out, indent=1, sort_keys=True)
    if a.out: open(a.out, 'w').write(text + '\n')
    else: print(text)

if __name__ == '__main__': main()
