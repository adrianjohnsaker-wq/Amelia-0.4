"""CYBERANIMA-1 step B, DEVELOPMENT PROBE P3 (SPEC_STEP_B.md section 6, D1). Not a study.

Base engine (run-2 DigitWorld). Per pair, two worlds with the same seed: LIVE deposits a feed at a zone Z_k after each
interval k (three channels, +0.12 each, capped at 2.5, as the Step-B channel); MONOLOGUE deposits nothing. Z_k comes from a
pair-seeded generator over the Time-Circuit zones, independent of the world. For each interval k+1 the share of actions
in Z_k (zone effect) and the focus mix of those actions (channel effect) are recorded. Live minus monologue, per pair.
Prediction (D1): no zone effect from movement, so any zone effect must come through births; the focus effect should appear.
  PYTHONDONTWRITEBYTECODE=1 python3 probe_base_zone_feed.py
"""
import json
import math
import os
import random
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import runb_engine as E  # noqa: E402

TIME_CIRCUIT = (1, 2, 4, 5, 7, 8)
EPS = 0.12
CAP = 2.5
K = int(os.environ.get('K', '1000'))
PAIRS = int(os.environ.get('PAIRS', '8'))


def run(seed, Z, feed_on):
    P = E.create_world(seed, cls=E.ActingWorld)
    i = 0
    prev = None
    shares, focus = [], [0, 0, 0]
    for k in range(1, K + 1):
        P.advance(until_time=float(k))
        evs = [e for e in P.log[i:] if e['event'] == 'field_harvest']
        i = len(P.log)
        if prev is not None and evs:
            fed = [e for e in evs if e['zone'] == prev]
            shares.append(len(fed) / len(evs))
            for e in fed:
                focus[e['focus']] += 1
        if feed_on:
            for f in range(3):
                P.field[Z[k]][f] = min(CAP, P.field[Z[k]][f] + EPS)
        prev = Z[k]
    tot = sum(focus)
    return statistics.fmean(shares), [c / tot for c in focus] if tot else [float('nan')] * 3


def summary(xs):
    n = len(xs)
    m = statistics.fmean(xs)
    se = statistics.stdev(xs) / math.sqrt(n)
    return {'mean': m, 'se': se, 't': m / se if se else float('nan'), 'n': n}


if __name__ == '__main__':
    dz, df = [[] for _ in range(3)], [[] for _ in range(3)]
    rows = []
    for p in range(PAIRS):
        seed = 72001 + p
        rng = random.Random(seed)
        Z = [rng.choice(TIME_CIRCUIT) for _ in range(K + 2)]
        sl, fl = run(seed, Z, True)
        sm, fm = run(seed, Z, False)
        rows.append({'seed': seed, 'share_live': sl, 'share_mono': sm, 'focus_live': fl, 'focus_mono': fm})
        dz[0].append(sl - sm)
        for c in range(3):
            df[c].append(fl[c] - fm[c])
        print('pair %d: zone share live %.4f mono %.4f diff %+.5f | focus diff %s' % (
            p, sl, sm, sl - sm, ['%+.4f' % (fl[c] - fm[c]) for c in range(3)]), flush=True)
    out = {'K': K, 'pairs': PAIRS, 'zone_share_diff': summary(dz[0]),
           'focus_share_diff': {str(c): summary(df[c]) for c in range(3)}, 'rows': rows}
    print('zone share (live minus monologue):', {k: round(v, 6) for k, v in out['zone_share_diff'].items()})
    for c in range(3):
        print('focus %d share (live minus monologue):' % c, {k: round(v, 6) for k, v in out['focus_share_diff'][str(c)].items()})
    with open(os.path.join(HERE, 'probe_base_zone_feed.json'), 'w') as f:
        json.dump(out, f, indent=1)
    print('written probe_base_zone_feed.json')
