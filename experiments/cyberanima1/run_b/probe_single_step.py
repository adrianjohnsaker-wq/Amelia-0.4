"""CYBERANIMA-1 step B, DEVELOPMENT PROBE P2 (SPEC_STEP_B.md sections 2, 5, 7; amendment A1). Not a study.

Lockstep driver. One tick = one action of the population: P.advance(until_actions=n+1), so exactly one act runs.
Amelia (0.4 Numogram) makes one transition on the population's zone X_t, cue kappa 0.35 (live and monologue). In the live arm
the feed deposits +0.12 per channel, capped at 2.5, at her new zone. On Warp entry she is re-seated into the Time-Circuit
by the pair's generator (tensors and memory kept; counted). Checks (G0): one act and one field_harvest per tick; births
minus deaths equals the living-count change from tick 2 on. Also: the feed's effect on P's field at the zones she visits,
ticks per second, and log size.
  PYTHONDONTWRITEBYTECODE=1 /home/user/venv-stepb/bin/python probe_single_step.py [ticks] [pairs]
"""
import json
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, REPO)
sys.path.insert(0, HERE)
import Numogram  # noqa: E402
import runb_engine as E  # noqa: E402

TIME_CIRCUIT = (1, 2, 4, 5, 7, 8)
WARP = (3, 6)
SCHEMA = 'amelia-p3.10-input-field-v1'
KAPPA = 0.35
EPS = 0.12
CAP = 2.5
NEUTRAL = {'schema': SCHEMA, 'zone_bias': [0.0] * 10, 'input_digest': 'probe'}


def cue_ctx(z):
    b = [0.0] * 10
    b[z] = KAPPA
    return {'schema': SCHEMA, 'zone_bias': b, 'input_digest': 'probe'}


def lockstep(seed_p, seed_a, T, feed_on):
    P = E.create_world(seed_p, cls=E.ActingWorld)
    A = Numogram.TensorBasedNumogramSystem(seed=seed_a, dimension=3)
    rng = random.Random(seed_a + 500)
    y = rng.choice(TIME_CIRCUIT)
    reseats = 0
    g0_fail = hv_fail = ident_fail = 0
    extinct_at = None
    visited = []
    living_prev = len(P.agents)
    t0 = time.time()
    done = 0
    for t in range(T):
        if not P.agents:
            extinct_at = t
            break
        acts0 = P.actions
        n0 = len(P.log)
        P.advance(until_actions=acts0 + 1)
        new = P.log[n0:]
        if P.actions != acts0 + 1:
            g0_fail += 1
        hv = [e for e in new if e['event'] == 'field_harvest']
        if len(hv) != 1:
            hv_fail += 1
        births = sum(1 for e in new if e['event'] == 'birth')
        deaths = sum(1 for e in new if e['event'] == 'death')
        if t >= 1 and (len(P.agents) - living_prev) != (births - deaths):
            ident_fail += 1
        living_prev = len(P.agents)
        x = hv[0]['zone'] if hv else None
        ctx = cue_ctx(x) if x is not None else NEUTRAL
        ynext = A.transition(y, ctx)['to']
        if ynext in WARP:
            reseats += 1
            ynext = rng.choice(TIME_CIRCUIT)
        if feed_on:
            for f in range(3):
                P.field[ynext][f] = min(CAP, P.field[ynext][f] + EPS)
        visited.append(ynext)
        y = ynext
        done += 1
    wall = time.time() - t0
    stock_visited = sum(sum(P.field[z]) for z in visited[-1000:]) / max(1, 3 * len(visited[-1000:]))
    return {'seed_p': seed_p, 'feed': feed_on, 'ticks_done': done, 'extinct_at': extinct_at,
            'G0_action_mismatch': g0_fail, 'G0_field_harvest_not_one': hv_fail,
            'identity_failures_from_tick_2': ident_fail, 'reseats': reseats,
            'ticks_per_second': done / wall if wall else None, 'log_events': len(P.log),
            'living_at_end': len(P.agents), 'mean_stock_at_visited_zones_last_1000': stock_visited}


if __name__ == '__main__':
    T = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    pairs = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    rows = []
    for p in range(pairs):
        sp, sa = 73001 + p, 73101 + p
        for feed_on in (True, False):
            r = lockstep(sp, sa, T, feed_on)
            rows.append(r)
            print(json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}), flush=True)
    with open(os.path.join(HERE, 'probe_single_step.json'), 'w') as f:
        json.dump(rows, f, indent=1)
    print('written probe_single_step.json')
