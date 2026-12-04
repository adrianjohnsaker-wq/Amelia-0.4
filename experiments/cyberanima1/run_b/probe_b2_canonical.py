"""CYBERANIMA-1 step B2, DEVELOPMENT PROBE (AMENDMENT_B2_CANONICAL.md section 6b; approved 4 December 2026). No result enters a study.

Run on Actions in the pinned environment, with CG_TOPOLOGY=canonical (the engine refuses otherwise):
  python3 probe_b2_canonical.py smoke       -> PROBE_B2_smoke.json       2 pairs, 3,000 ticks; checks the code path only
  python3 probe_b2_canonical.py dose V1     -> PROBE_B2_dose_V1.json     probe_dose_look.py's rule and run, on canonical,
  python3 probe_b2_canonical.py dose plain  -> PROBE_B2_dose_plain.json    under the V1 engine the arms run under, and under the
                                                                           plain engine the registered look ran under
  python3 probe_b2_canonical.py pairs       -> PROBE_B2_pairs.json       the live and shuffled arms, full length (T_FULL), all
                                                                           PAIRS pairs, at the primary ceiling, the registered
                                                                           seeds, under V1: retention, extinction, G4 and, for
                                                                           information only, the live-minus-shuffled C and U
"""
import json
import multiprocessing as mp
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stepb2_engine as S  # noqa: E402  (the B2 driver; its guard refuses unless CG_TOPOLOGY is canonical)


# ---- the live and shuffled arms ----------------------------------------------------------------------------------------

def job_pair(args):
    p, C, T = args
    S.install_variant()
    import runb_engine as E
    live = S.run_pop(E, p, C, T, 'live')
    shuf = S.run_pop(E, p, C, T, 'shuf', Ylive=live['Y'])
    L = min(live['T'], shuf['T'])
    seg = T // S.SEGMENTS
    row = {'pair': p, 'T_live': int(live['T']), 'T_shuf': int(shuf['T']), 'prefix': int(L), 'retained': bool(L >= seg),
           'extinct_live': live['stats']['extinct_at'], 'extinct_shuf': shuf['stats']['extinct_at'],
           'bookkeeping_ok': bool(S.bookkeeping_ok(live['stats']) and S.bookkeeping_ok(shuf['stats']))}
    off = float(live['OFFERED'][:L].sum())
    ref = float(live['REFUSED'][:L].sum())
    row['refused_share_live'] = (ref / off) if off > 0 else None
    if row['retained']:
        gl = S.directional_gain(np.arange(L), live['X'][:L], np.arange(L) - 0.5, live['Y'][:L])
        gs = S.directional_gain(np.arange(L), shuf['X'][:L], np.arange(L) - 0.5, shuf['Y'][:L])
        row.update({'C_live': float(gl['corrected']), 'C_shuf': float(gs['corrected']),
                    'flagged_live': bool(gl['flagged']), 'flagged_shuf': bool(gs['flagged']),
                    'U_live': S.U_over(live['pl'], live['ps'], live['FLAG'], 0, L)['U'],
                    'U_shuf': S.U_over(shuf['pl'], shuf['ps'], shuf['FLAG'], 0, L)['U']})
    return row


def pairs(T, n, C):
    ctx = mp.get_context('spawn')
    with ProcessPoolExecutor(max_workers=4, mp_context=ctx) as ex:
        rows = list(ex.map(job_pair, [(p, C, T) for p in range(n)], chunksize=1))
    seg = T // S.SEGMENTS
    min_retained = (S.RETAIN_OF_32 * n + 31) // 32
    kept = [r for r in rows if r['retained']]
    refused = [r['refused_share_live'] for r in kept if r['refused_share_live'] is not None]
    g4 = float(np.mean(refused)) if refused else None
    out = {'topology': S.TOPOLOGY, 'engine': 'V1 (the arms run under it)',
           'what': 'DEVELOPMENT PROBE, no result enters a study: live and shuffled arms on the canonical partition',
           'T': T, 'pairs': n, 'ceiling': C, 'min_prefix_ticks': seg, 'min_retained': min_retained,
           'retained': len(kept), 'retention_ok': bool(len(kept) >= min_retained),
           'extinct_live': sum(1 for r in rows if r['extinct_live'] is not None),
           'extinct_shuf': sum(1 for r in rows if r['extinct_shuf'] is not None),
           'G4_mean_refused_share_live_retained': g4, 'G4_maximum': S.G4_MAX_REFUSED,
           'G4_would_pass': bool(g4 is not None and g4 <= S.G4_MAX_REFUSED),
           'information_only': {}, 'rows': rows, 'environment': S.environment()}
    if len(kept) >= 2:
        out['information_only'] = {
            'C_live_minus_shuf': S.contrast(np.array([r['C_live'] - r['C_shuf'] for r in kept], dtype=float)),
            'U_live_minus_shuf': S.contrast(np.array([r['U_live'] - r['U_shuf'] for r in kept], dtype=float))}
    return out


# ---- the dose rule, re-measured (probe_dose_look.py's own run and rule) -------------------------------------------------

_D = None


def _init_dose(variant):
    global _D
    if variant == 'V1':
        S.install_variant()
    import probe_dose_look as D
    _D = D


def _dose_job(args):
    eps, p = args
    return _D.run(73001 + p, 73101 + p, eps)


def dose(variant):
    import probe_dose_look as D          # the registered look: its DOSES, PAIRS, T, WINDOW and run()
    jobs = [(eps, p) for eps in D.DOSES for p in range(D.PAIRS)]
    ctx = mp.get_context('spawn')
    with ProcessPoolExecutor(max_workers=4, mp_context=ctx, initializer=_init_dose, initargs=(variant,)) as ex:
        res = list(ex.map(_dose_job, jobs, chunksize=1))
    table = {}
    for eps in D.DOSES:
        rows = [r for (e, _), r in zip(jobs, res) if e == eps]
        table[str(eps)] = {'refused_share_mean': float(np.mean([r['refused_share'] for r in rows])),
                           'refused_share_by_pair': [r['refused_share'] for r in rows],
                           'mean_stock_tc': float(np.mean([r['mean_stock_tc'] for r in rows])),
                           'living_mean': float(np.mean([r['living_mean'] for r in rows])), 'rows': rows}
    ok = [e for e in D.DOSES if table[str(e)]['refused_share_mean'] <= 0.05]
    return {'topology': S.TOPOLOGY,
            'engine': 'V1 (the arms run under it)' if variant == 'V1' else 'plain (no V1; as the registered look ran)',
            'what': 'DEVELOPMENT PROBE, no result enters a study: the probe_dose_look.py rule and run, re-measured on canonical',
            'rule': 'largest candidate dose whose mean refused share is at most 0.05 (probe_dose_look.py)',
            'table': table, 'chosen_by_rule': max(ok) if ok else None, 'registered_dose_hybrid': 0.015,
            'environment': S.environment()}


if __name__ == '__main__':
    t0 = time.time()
    args = sys.argv[1:]
    if args == ['smoke']:
        name, out = 'PROBE_B2_smoke.json', pairs(3000, 2, S.PRIMARY_C)
    elif args == ['pairs']:
        name, out = 'PROBE_B2_pairs.json', pairs(S.T_FULL, S.PAIRS, S.PRIMARY_C)
    elif len(args) == 2 and args[0] == 'dose' and args[1] in ('V1', 'plain'):
        name, out = f'PROBE_B2_dose_{args[1]}.json', dose(args[1])
    else:
        raise SystemExit(__doc__)
    out['seconds'] = round(time.time() - t0)
    with open(os.path.join(HERE, name), 'w') as f:
        json.dump(out, f, indent=1, default=float)
    print(name, {k: out[k] for k in ('retained', 'retention_ok', 'extinct_live', 'extinct_shuf',
                                     'G4_mean_refused_share_live_retained', 'chosen_by_rule', 'seconds') if k in out}, flush=True)
