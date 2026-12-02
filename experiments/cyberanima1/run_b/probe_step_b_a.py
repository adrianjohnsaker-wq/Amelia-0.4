"""CYBERANIMA-1, step B: DEVELOPMENT PROBE of the Amelia side. Not a study; no result enters one.

Checks, on the 0.4 Numogram unchanged:
  (1) torch and the Numogram load; the Warp's exits in the topology mask (SPEC_STEP_B.md section 3).
  (2) the cue's exact effect (gate G2) at kappa 0.35 and 1.0 over visited states.
  (3) the closed-form row used for the reading statistic U equals predict_transitions (SPEC_STEP_B.md section 4).
  (4) U on a positive control (a symbol that answers Amelia's next zone with probability q) and on negative controls.
  (5) the speed of one transition with a cue.
Run with the environment that has torch:
  /home/user/venv-stepb/bin/python probe_step_b_a.py
"""
import json
import math
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, REPO)
import numpy as np  # noqa: E402
import torch  # noqa: E402
import Numogram  # noqa: E402
from FullNumogram import FULL_NUMOGRAM_TOPOLOGY_MASK as MASK_LIST  # noqa: E402

TIME_CIRCUIT = (1, 2, 4, 5, 7, 8)
WARP = (3, 6)
MASK = np.array(MASK_LIST, dtype=np.float64)
SCHEMA = 'amelia-p3.10-input-field-v1'
NEUTRAL = {'schema': SCHEMA, 'zone_bias': [0.0] * 10, 'input_digest': 'probe'}


def cue(z, kappa):
    b = [0.0] * 10
    b[z] = kappa
    return {'schema': SCHEMA, 'zone_bias': b, 'input_digest': 'probe'}


def base_row(a, origin):
    """Pre-cue row for origin: mask * (transition row + magnetism + tensor strength). Pure, from the state."""
    strength = float(a.zone_tensors[origin].mean(dim=0).mean())
    row = (a.transition_tensor[origin] + a.zone_magnetism[origin] + strength) * a.topology_mask[origin]
    return row.double().cpu().numpy()


def row_with_cue(base, origin, z, kappa):
    """Exact distribution under a cue of kappa on zone z; mirrors predict_transitions' algebra.
    predict_transitions multiplies the bias by the topology mask before clamping, so the bias on z is kappa * MASK[origin][z]."""
    v = base.copy()
    if z is not None:
        v[z] += kappa * MASK[origin][z]
    v = np.maximum(v, 0.0)
    tot = float(v.sum())
    if not (tot > 0.0 and math.isfinite(tot)):
        return np.full(10, 0.1), True
    return v / tot, False


def reach(z):
    seen, frontier = {z}, [z]
    while frontier:
        u = frontier.pop()
        for v in range(10):
            if MASK[u][v] and v not in seen:
                seen.add(v)
                frontier.append(v)
    return sorted(seen)


def scramble(xs, window, rng):
    out = []
    for i in range(0, len(xs), window):
        block = list(xs[i:i + window])
        rng.shuffle(block)
        out.extend(block)
    return out


def U_statistic(origins, nexts, bases, xs, xs_scr, kappa):
    d = []
    for o, n, b, x, xsc in zip(origins, nexts, bases, xs, xs_scr):
        p_live = row_with_cue(b, o, x, kappa)[0][n]
        p_scr = row_with_cue(b, o, xsc, kappa)[0][n]
        d.append(p_live - p_scr)
    d = np.asarray(d)
    return float(d.mean()), float(d.std(ddof=1) / math.sqrt(len(d)))


def main():
    out = {'torch': torch.__version__, 'numpy': np.__version__, 'warp_reach': {}, 'checks': {}}
    print('torch', torch.__version__, 'numpy', np.__version__)
    for z in WARP:
        out['warp_reach'][z] = reach(z)
        print('zones reachable from', z, '=', reach(z))

    # (3) the closed form against the module itself, at states visited by a neutral run
    a = Numogram.TensorBasedNumogramSystem(seed=5, dimension=3)
    rng = random.Random(5)
    y = rng.choice(TIME_CIRCUIT)
    max_err = 0.0
    fallbacks = 0
    for _ in range(300):
        base = base_row(a, y)
        for kappa in (0.0, 0.35, 1.0):
            for z in range(10):
                mod, fb = a.predict_transitions(y, cue(z, kappa) if kappa else NEUTRAL)
                mine, fb2 = row_with_cue(base, y, z if kappa else None, kappa)
                max_err = max(max_err, float(np.max(np.abs(np.asarray(mod.tolist()) - mine))))
                fallbacks += int(bool(fb))
        y = a.transition(y, NEUTRAL)['to']
    out['checks']['closed_form_max_abs_error'] = max_err
    out['checks']['module_fallbacks_seen'] = fallbacks
    print('closed form vs predict_transitions: max abs error %.2e (fallbacks seen %d)' % (max_err, fallbacks))

    # (2) G2: the cue's exact effect over visited states
    for kappa in (0.35, 1.0):
        a = Numogram.TensorBasedNumogramSystem(seed=6, dimension=3)
        y = rng.choice(TIME_CIRCUIT)
        tv, dp_on, n = [], [], 0
        for _ in range(2000):
            pn, _ = a.predict_transitions(y, NEUTRAL)
            pn = np.asarray(pn.tolist())
            for z in range(10):
                pc, _ = a.predict_transitions(y, cue(z, kappa))
                pc = np.asarray(pc.tolist())
                tv.append(0.5 * float(np.abs(pc - pn).sum()))
                dp_on.append(float(pc[z] - pn[z]))
                n += 1
            y = a.transition(y, NEUTRAL)['to']
        out['checks']['G2_kappa_%s' % kappa] = {'mean_total_variation': float(np.mean(tv)), 'mean_delta_p_on_cued_zone': float(np.mean(dp_on)), 'n': n}
        print('G2 kappa %.2f: mean total variation %.5f, mean change in P(cued zone) %+.5f over %d cue settings' % (kappa, np.mean(tv), np.mean(dp_on), n))

    # (4) U on a neutral path: positive control (symbol answers Amelia's next zone with probability q), negative controls
    N = 20000
    W = 24
    a = Numogram.TensorBasedNumogramSystem(seed=7, dimension=3)
    rng = random.Random(7)
    y = rng.choice(TIME_CIRCUIT)
    origins, nexts, bases = [], [], []
    for _ in range(N):
        bases.append(base_row(a, y))
        ev = a.transition(y, NEUTRAL)
        origins.append(y)
        nexts.append(ev['to'])
        y = ev['to']
    controls = {}
    for q in (0.0, 0.1, 0.3):
        xs = [nexts[t] if rng.random() < q else rng.randrange(10) for t in range(N)]
        xs_scr = scramble(xs, W, rng)
        controls['answers_next_zone_q_%s' % q] = U_statistic(origins, nexts, bases, xs, xs_scr, kappa=0.35)
    xs = [rng.randrange(10) for _ in range(N)]
    controls['independent_uniform'] = U_statistic(origins, nexts, bases, xs, scramble(xs, W, rng), kappa=0.35)
    shuffled = nexts[:]
    rng.shuffle(shuffled)
    controls['next_zone_shuffled_globally'] = U_statistic(origins, nexts, bases, shuffled, scramble(shuffled, W, rng), kappa=0.35)
    out['checks']['U_controls'] = {k: {'mean': v[0], 'se': v[1]} for k, v in controls.items()}
    for k, (m, se) in controls.items():
        print('U %-28s mean %+.6f  se %.6f' % (k, m, se))

    # (5) speed of one transition with a cue (live loop, cue = a fixed zone)
    a = Numogram.TensorBasedNumogramSystem(seed=8, dimension=3)
    y = rng.choice(TIME_CIRCUIT)
    t0 = time.time()
    steps = 5000
    for i in range(steps):
        y = a.transition(y, cue(i % 10, 0.35))['to']
    rate = steps / (time.time() - t0)
    out['checks']['transitions_per_second_with_cue'] = rate
    print('transitions per second with a cue: %.0f' % rate)

    path = os.path.join(HERE, 'probe_step_b_a.json')
    with open(path, 'w') as f:
        json.dump(out, f, indent=1, default=float)
    print('written', path)


if __name__ == '__main__':
    main()
