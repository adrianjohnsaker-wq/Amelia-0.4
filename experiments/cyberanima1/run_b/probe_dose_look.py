"""CYBERANIMA-1 step B, DEVELOPMENT dose look (SPEC_STEP_B.md D4; no result enters a study).

Live lockstep (the Amelia-side cue of kappa 0.35, the feed at her new zone, re-seating on Warp entry) at four candidate
doses per tick, on four development pairs (population seeds 73001 to 73004, Amelia seeds 73101 to 73104), 20,000 ticks each.
Measured over the last 5,000 ticks: the share of the offered feed refused at the field cap, the mean stock of the
Time-Circuit zones, and the mean living count.
Rule (fixed before the look): the registered dose is the largest candidate whose refused share is at most 5 percent.
  PYTHONDONTWRITEBYTECODE=1 /home/user/venv-stepb/bin/python probe_dose_look.py
"""
import json
import os
import random
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, REPO)
sys.path.insert(0, HERE)
import Numogram  # noqa: E402
import runb_engine as E  # noqa: E402

TC = (1, 2, 4, 5, 7, 8)
WARP = (3, 6)
SCHEMA = 'amelia-p3.10-input-field-v1'
KAPPA = 0.35
CAP = 2.5
DOSES = (0.12, 0.06, 0.03, 0.015)
T = 20000
WINDOW = 5000
PAIRS = 4


def cue_ctx(z):
    b = [0.0] * 10
    b[z] = KAPPA
    return {'schema': SCHEMA, 'zone_bias': b, 'input_digest': 'probe'}


def run(seed_p, seed_a, eps):
    P = E.create_world(seed_p, cls=E.ActingWorld)
    A = Numogram.TensorBasedNumogramSystem(seed=seed_a, dimension=3)
    rng = random.Random(seed_a + 500)
    y = rng.choice(TC)
    offered = refused = 0.0
    stock, living = [], []
    t = 0
    for t in range(T):
        if not P.agents:
            break
        P.advance(until_actions=P.actions + 1)
        x = P.rec_z[-1]
        ynext = A.transition(y, cue_ctx(x))['to']
        if ynext in WARP:
            ynext = rng.choice(TC)
        for f in range(3):
            before = P.field[ynext][f]
            after = min(CAP, before + eps)
            if t >= T - WINDOW:
                offered += eps
                refused += eps - (after - before)
            P.field[ynext][f] = after
        if t >= T - WINDOW:
            stock.append(statistics.fmean(sum(P.field[z]) / 3 for z in TC))
            living.append(len(P.agents))
        y = ynext
    return {'refused_share': refused / offered if offered else float('nan'),
            'mean_stock_tc': statistics.fmean(stock) if stock else float('nan'),
            'living_mean': statistics.fmean(living) if living else float('nan'), 'ticks': t + 1}


if __name__ == '__main__':
    table = {}
    for eps in DOSES:
        rows = [run(73001 + p, 73101 + p, eps) for p in range(PAIRS)]
        table[str(eps)] = {'refused_share_mean': statistics.fmean(r['refused_share'] for r in rows),
                           'refused_share_by_pair': [r['refused_share'] for r in rows],
                           'mean_stock_tc': statistics.fmean(r['mean_stock_tc'] for r in rows),
                           'living_mean': statistics.fmean(r['living_mean'] for r in rows), 'rows': rows}
        print(eps, {k: round(v, 4) for k, v in table[str(eps)].items() if isinstance(v, float)}, flush=True)
    ok = [e for e in DOSES if table[str(e)]['refused_share_mean'] <= 0.05]
    chosen = max(ok) if ok else None
    out = {'rule': 'largest candidate dose whose mean refused share is at most 0.05', 'table': table, 'chosen_by_rule': chosen}
    with open(os.path.join(HERE, 'probe_dose_look.json'), 'w') as f:
        json.dump(out, f, indent=1, default=float)
    print('chosen by the rule:', chosen)
