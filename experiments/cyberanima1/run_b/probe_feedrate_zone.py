"""CYBERANIMA-1 step B, DEVELOPMENT PROBE P3b (SPEC_STEP_B.md section 6 D1; amendment A2). Not a study.

A2's zone test deposited one feed per interval. The step-B lockstep deposits on every tick, about 25 times that dose.
This repeats the zone test at the step-B rate with the single-step driver. Per pair, two worlds with the same seed:
LIVE deposits +0.12 per channel (capped at 2.5) at a pair-seeded Time-Circuit zone Z_t after every tick t; MONOLOGUE deposits
nothing. Z is independent of the population. Measures, live minus monologue:
  (i)  TC share: the share of actions in the Time-Circuit zones (the zones fed);
  (ii) fed-zone match, difference-in-differences: P(next act's zone = Z_t) minus P(next act's zone = Z_{t+7}), within
       each arm, then live minus monologue. Z_{t+7} is not yet fed when the next act happens, so it is the within-arm control.
  PYTHONDONTWRITEBYTECODE=1 python3 probe_feedrate_zone.py [ticks] [pairs]
"""
import json
import math
import os
import random
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import runb_engine as E  # noqa: E402

TC = (1, 2, 4, 5, 7, 8)
EPS = 0.12
CAP = 2.5
LAG = 7


def run(seed, Z, T, feed_on):
    P = E.create_world(seed, cls=E.ActingWorld)
    xs = []
    for t in range(T):
        if not P.agents:
            break
        P.advance(until_actions=P.actions + 1)
        xs.append(P.rec_z[-1])
        if feed_on:
            for f in range(3):
                P.field[Z[t]][f] = min(CAP, P.field[Z[t]][f] + EPS)
    n = len(xs)
    tc_share = sum(1 for x in xs if x in TC) / n
    fed = [xs[t + 1] == Z[t] for t in range(n - 1)]
    ctrl = [xs[t + 1] == Z[t + LAG] for t in range(n - LAG - 1)]
    m = min(len(fed), len(ctrl))
    did_part = statistics.fmean(fed[:m]) - statistics.fmean(ctrl[:m])
    return tc_share, did_part, len(P.agents), n


def summary(xs):
    m = statistics.fmean(xs)
    se = statistics.stdev(xs) / math.sqrt(len(xs))
    return {'mean': m, 'se': se, 't': m / se if se else float('nan'), 'n': len(xs)}


if __name__ == '__main__':
    T = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    pairs = int(sys.argv[2]) if len(sys.argv) > 2 else 16
    d_tc, d_did, rows = [], [], []
    t0 = time.time()
    for p in range(pairs):
        seed = 74001 + p
        rng = random.Random(seed)
        Z = [rng.choice(TC) for _ in range(T + LAG + 2)]
        tl, dl, nl, kl = run(seed, Z, T, True)
        tm, dm, nm, km = run(seed, Z, T, False)
        d_tc.append(tl - tm)
        d_did.append(dl - dm)
        rows.append({'seed': seed, 'tc_live': tl, 'tc_mono': tm, 'did_live': dl, 'did_mono': dm,
                     'living_live_end': nl, 'living_mono_end': nm})
        print('pair %d: TC share live %.4f mono %.4f | match DiD live %+.4f mono %+.4f | living end live %d mono %d (%.0f s)'
              % (p, tl, tm, dl, dm, nl, nm, time.time() - t0), flush=True)
    out = {'T': T, 'pairs': pairs, 'lag': LAG, 'tc_share_diff': summary(d_tc), 'match_did_diff': summary(d_did), 'rows': rows}
    print('TC share (live minus monologue):', {k: round(v, 5) for k, v in out['tc_share_diff'].items()})
    print('fed-zone match DiD (live minus monologue):', {k: round(v, 5) for k, v in out['match_did_diff'].items()})
    with open(os.path.join(HERE, 'probe_feedrate_zone.json'), 'w') as f:
        json.dump(out, f, indent=1)
    print('written probe_feedrate_zone.json')
