"""CYBERANIMA-1 step B, DEVELOPMENT PROBE: how soon the 0.4 Numogram enters the Warp {3, 6}, which its topology never leaves
(probe_step_b_a.py, warp_reach). Starts as SPEC_STEP_B.md section 3 (seeds 71101 to 71132, a Time-Circuit start).
Two cue conditions: none, and a uniform random cue at kappa 0.35. Stops at entry or after 120,960 ticks. Not a study.
  PYTHONDONTWRITEBYTECODE=1 /home/user/venv-stepb/bin/python probe_warp_entry.py
"""
import json
import os
import random
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, REPO)
import Numogram  # noqa: E402

TIME_CIRCUIT = (1, 2, 4, 5, 7, 8)
WARP = (3, 6)
MAX_TICKS = 120960
SCHEMA = 'amelia-p3.10-input-field-v1'


def first_entry(seed, random_cue):
    a = Numogram.TensorBasedNumogramSystem(seed=seed, dimension=3)
    rng = random.Random(seed + 1000)
    y = rng.choice(TIME_CIRCUIT)
    for t in range(MAX_TICKS):
        if y in WARP:
            return t
        if random_cue:
            b = [0.0] * 10
            b[rng.randrange(10)] = 0.35
            ctx = {'schema': SCHEMA, 'zone_bias': b, 'input_digest': 'probe'}
        else:
            ctx = {'schema': SCHEMA, 'zone_bias': [0.0] * 10, 'input_digest': 'probe'}
        y = a.transition(y, ctx)['to']
    return None


def summary(times):
    done = [t for t in times if t is not None]
    never = len(times) - len(done)
    return {'n': len(times), 'entered': len(done), 'never_within_120960': never,
            'median': statistics.median(done) if done else None, 'min': min(done) if done else None,
            'max': max(done) if done else None}


if __name__ == '__main__':
    out = {}
    for label, rc in (('no_cue', False), ('uniform_cue_kappa_0.35', True)):
        times = [first_entry(s, rc) for s in range(71101, 71133)]
        out[label] = summary(times)
        out[label]['times'] = times
        print(label, {k: v for k, v in out[label].items() if k != 'times'}, flush=True)
    with open(os.path.join(HERE, 'probe_warp_entry.json'), 'w') as f:
        json.dump(out, f, indent=1)
    print('written probe_warp_entry.json')
