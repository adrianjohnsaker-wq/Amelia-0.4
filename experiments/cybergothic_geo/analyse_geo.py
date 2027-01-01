"""Analysis for GEO-1 (see REGISTRATION.md).  Seed-cluster bootstrap, 20,000 resamples (one resampling for all contrasts); label geo-1-v1-<topology>.  Outcomes: living hosts (L) and founder-lineage entropy in nats (E).
Windows: early = mean of the snapshots at 120, 180, 240; late = mean of the snapshots at 480, 540, 600 (the 600-arms).  B arms are read at 240.  C contrasts use eligible worlds only (every stratum holds >= 3 agents at t=60).
Holm step-down at 0.05 over 28 claims, within each topology, two-sided (each in E and L unless stated):
  B (memory, 6): B1 shockdead - random; B2 shocksurv - random; B3 held - natural; B4 random - natural; B5 shockdead - natural; B6 natural - cut   [t = 240]
  A (scar, 3): A1 PAIRED WINDOW late(shock1 - noshock) [primary]; A2 TREND (late gap) - (early gap); A3 late(shock1 - shock1_cut)
  C (depth, 5): C1 plex - rand3; C2 warp - rand3; C3 circuit - rand3; C4 plex - circuit; C5 warp - circuit   [late window, eligible worlds]
Each contrast is also given a flag for lying wholly inside the equivalence margins (+-5 hosts, +-0.15 nats).  Secondary, untested: arm means at every recorded time, extinct counts, realised reinjections (window 60 <= t < 150 for the B arms), eligible worlds, gaps at single times."""
import argparse, json, lzma, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar'))
from analyse import rng_for, holm
B = 20000
LATE, EARLY = ('480', '540', '600'), ('120', '180', '240')
MARGIN = {'L': 5.0, 'E': 0.15}
KEY = {'L': 'living', 'E': 'entropy'}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('results'); ap.add_argument('--out'); ap.add_argument('--label', required=True); a = ap.parse_args()
    import geo_world as G
    rows = json.loads(lzma.decompress(open(a.results, 'rb').read())); n = len(rows)
    el = np.array([r['arms']['noshock']['eligible'] for r in rows], bool)
    X = lambda arm, k, t: np.array([r['arms'][arm][t][k] for r in rows], float)
    W = lambda arm, k, ts: np.mean([X(arm, k, t) for t in ts], 0)
    mask = lambda v: np.where(el, v, np.nan)
    claims = {}
    for o, k in KEY.items():
        x = lambda arm: X(arm, k, '240')
        for name, (p, q) in {'B1_shockdead_random': ('shockdead', 'random'), 'B2_shocksurv_random': ('shocksurv', 'random'), 'B3_held_natural': ('held', 'natural'), 'B4_random_natural': ('random', 'natural'),
                             'B5_shockdead_natural': ('shockdead', 'natural'), 'B6_natural_cut': ('natural', 'cut')}.items(): claims[name + '_' + o] = x(p) - x(q)
        gap = lambda ts: W('shock1', k, ts) - W('noshock', k, ts)
        claims['A1_scar_window_' + o] = gap(LATE); claims['A2_trend_' + o] = gap(LATE) - gap(EARLY); claims['A3_return_dependence_' + o] = W('shock1', k, LATE) - W('shock1_cut', k, LATE)
        late = lambda arm: W(arm, k, LATE)
        for name, (p, q) in {'C1_plex_rand3': ('plex', 'rand3'), 'C2_warp_rand3': ('warp', 'rand3'), 'C3_circuit_rand3': ('circuit', 'rand3')}.items(): claims[name + '_' + o] = mask(late(p) - late(q))
        claims['C4_plex_circuit_' + o] = mask(late('plex') - late('circuit')); claims['C5_warp_circuit_' + o] = mask(late('warp') - late('circuit'))
    other = {}
    for arm in G.ARMS:
        end = '240' if arm in G.ARMS_B else '600'
        other[arm + '_extinct'] = (X(arm, 'living', end) == 0).astype(float)
        other[arm + '_reinjections'] = np.array([r['arms'][arm]['ret']['reinjections'] for r in rows], float)
        if arm in G.ARMS_B: other[arm + '_window_reinjections'] = np.array([r['arms'][arm]['ret']['window'] for r in rows], float)
    for o, k in KEY.items():
        for t in ('120', '240', '360', '480', '600'): other['gap_shock1_noshock_%s_t%s' % (o, t)] = X('shock1', k, t) - X('noshock', k, t)
    other['eligible'] = el.astype(float)
    rng = rng_for(a.label); idxs = [rng.integers(0, n, n) for _ in range(B)]
    out = dict(seeds=n, eligible_worlds=int(el.sum()), contrasts={}, arm_means={})
    for k, v in {**claims, **other}.items():
        d = np.array([np.nanmean(v[i]) if np.isfinite(v[i]).any() else np.nan for i in idxs]); lo, hi = float(np.nanpercentile(d, 2.5)), float(np.nanpercentile(d, 97.5))
        out['contrasts'][k] = dict(estimate=float(np.nanmean(v)), ci=[lo, hi], p=float(min(1., 2 * (min((d <= 0).sum(), (d >= 0).sum()) + 1) / (B + 1))))
    for k, c in out['contrasts'].items():
        if k in claims:
            m = MARGIN[k[-1]]; c['inside_margin'] = bool(c['ci'][0] > -m and c['ci'][1] < m); c['beyond_negative_margin'] = bool(c['ci'][1] < -m); c['beyond_positive_margin'] = bool(c['ci'][0] > m)
    for arm in G.ARMS:
        ts = ('60', '61', '120', '150', '151', '180', '240') if arm in G.ARMS_B else ('60', '61') + G.TIMES_LONG and ('60', '61', '120', '180', '240', '300', '360', '420', '480', '540', '600')
        rr = [r for r in rows if r['arms'][arm]['eligible']] if arm in G.ARMS_C else rows
        out['arm_means'][arm] = {t: {k: float(np.mean([r['arms'][arm][t][k] for r in rr])) for k in ('living', 'lineages', 'entropy', 'births', 'meltdowns', 'failed_prophecy', 'reinjected', 'corpses')} for t in ts}
        out['arm_means'][arm]['n'] = len(rr)
    out['holm'] = holm({k: out['contrasts'][k]['p'] for k in claims})
    text = json.dumps(out, indent=1, sort_keys=True)
    if a.out: open(a.out, 'w').write(text + '\n')
    else: print(text)

if __name__ == '__main__': main()
