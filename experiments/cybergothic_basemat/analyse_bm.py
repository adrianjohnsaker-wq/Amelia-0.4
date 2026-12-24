"""Analysis for BASE-1 (see REGISTRATION.md).  Seed-cluster bootstrap, 20,000 resamples (one resampling shared by all contrasts); label base-1-v1-<topology> passed on the command line.  All at 240 units.
Holm step-down at 0.05 over eight, two-sided:
  F1 cut - natural, living hosts            F2 cut - natural, founder-lineage entropy (nats)         F3 cut - natural, share of populations extinct
  F4 inert - natural, living hosts          F5 inert - natural, founder-lineage entropy
  F6 nosalvage - natural, living hosts   F7 nosalvage - natural, founder-lineage entropy   F8 cutboth - cut, living hosts (does the heat's matter add anything once the dead are cut?)
Interval claims (not Holm-tested): matter without virulence is 'equivalent' if the 95% interval of F4 lies inside +-5 hosts and of F5 inside +-0.15 nats.
Secondary, untested: lineages, distinct genomes, births, meltdown and failed-forecast deaths, reinjections, at 60, 120, 180, 240."""
import argparse, json, lzma, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar'))
from analyse import rng_for, holm
B = 20000; ARMS = ('natural', 'cut', 'inert', 'nosalvage', 'cutboth')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('results'); ap.add_argument('--out'); ap.add_argument('--label', required=True); a = ap.parse_args()
    rows = json.loads(lzma.decompress(open(a.results, 'rb').read())); n = len(rows)
    X = lambda arm, t, k: np.array([r['arms'][arm][t][k] for r in rows], float)
    ext = lambda arm: (X(arm, '240', 'living') == 0).astype(float)
    holm_stats = {'F1_cut_living': X('cut', '240', 'living') - X('natural', '240', 'living'), 'F2_cut_entropy': X('cut', '240', 'entropy') - X('natural', '240', 'entropy'),
                  'F3_cut_extinct': ext('cut') - ext('natural'), 'F4_inert_living': X('inert', '240', 'living') - X('natural', '240', 'living'),
                  'F5_inert_entropy': X('inert', '240', 'entropy') - X('natural', '240', 'entropy'),
                  'F6_nosalvage_living': X('nosalvage', '240', 'living') - X('natural', '240', 'living'), 'F7_nosalvage_entropy': X('nosalvage', '240', 'entropy') - X('natural', '240', 'entropy'),
                  'F8_cutboth_vs_cut_living': X('cutboth', '240', 'living') - X('cut', '240', 'living')}
    other = {}
    for k in ('lineages', 'genomes', 'births', 'meltdowns', 'failed_prophecy', 'reinjected', 'salvaged'):
        other['cut_' + k] = X('cut', '240', k) - X('natural', '240', k); other['inert_' + k] = X('inert', '240', k) - X('natural', '240', k); other['nosalvage_' + k] = X('nosalvage', '240', k) - X('natural', '240', k)
    other['cut_living_120'] = X('cut', '120', 'living') - X('natural', '120', 'living'); other['cut_entropy_120'] = X('cut', '120', 'entropy') - X('natural', '120', 'entropy')
    rng = rng_for(a.label); idxs = [rng.integers(0, n, n) for _ in range(B)]
    out = dict(seeds=n, contrasts={}, arm_means={})
    for k, v in {**holm_stats, **other}.items():
        d = np.array([v[i].mean() for i in idxs]); lo, hi = float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))
        out['contrasts'][k] = dict(estimate=float(v.mean()), ci=[lo, hi], p=float(min(1., 2 * (min((d <= 0).sum(), (d >= 0).sum()) + 1) / (B + 1))))
    out['contrasts']['F4_inert_living']['inside_pm5'] = bool(out['contrasts']['F4_inert_living']['ci'][0] > -5 and out['contrasts']['F4_inert_living']['ci'][1] < 5)
    out['contrasts']['F5_inert_entropy']['inside_pm015'] = bool(out['contrasts']['F5_inert_entropy']['ci'][0] > -.15 and out['contrasts']['F5_inert_entropy']['ci'][1] < .15)
    for arm in ARMS:
        out['arm_means'][arm] = {t: {k: float(X(arm, t, k).mean()) for k in ('living', 'lineages', 'entropy', 'genomes', 'births', 'meltdowns', 'failed_prophecy', 'reinjected', 'salvaged', 'corpses')} for t in ('60', '120', '180', '240')}
        out['arm_means'][arm]['extinct_by_240'] = int(ext(arm).sum())
    out['holm'] = holm({k.split('_')[0]: out['contrasts'][k]['p'] for k in holm_stats})
    text = json.dumps(out, indent=1, sort_keys=True)
    if a.out: open(a.out, 'w').write(text + '\n')
    else: print(text)

if __name__ == '__main__': main()
