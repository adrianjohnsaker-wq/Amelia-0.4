"""Fresh, non-selected early-horizon preflight with sealed source responses."""
import argparse
import hashlib
import json
import os
import random
import subprocess
import sys
from pathlib import Path

from development_adaptive import select, top
from development_robust import one
from exact_filter import ExactCyclicObserver
from opaque_source import EMISSIONS, GOALS, OpaqueCyclicSource, transition
from short_baseline import ShortWindowBaseline

HERE = Path(__file__).resolve().parent


def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False)


def digest(x):
    return hashlib.sha256(canonical(x).encode()).hexdigest()


class Journal:
    def __init__(self, path):
        self.path = path
        self.file = path.open('x', encoding='utf-8')
        self.previous = '0' * 64
        self.sequence = 0

    def add(self, kind, case, data):
        event = {'sequence': self.sequence, 'previous': self.previous,
                 'kind': kind, 'case_id': case, 'data': data}
        event['sha256'] = digest(event)
        self.file.write(canonical(event) + '\n')
        self.file.flush()
        os.fsync(self.file.fileno())
        self.sequence += 1
        self.previous = event['sha256']
        return event['sha256']

    def close(self):
        self.file.close()


class Source:
    def __init__(self):
        self.process = subprocess.Popen([sys.executable, str(HERE / 'source_worker.py')],
                                        stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                        text=True, bufsize=1)
        line = self.process.stdout.readline()
        if not line:
            raise RuntimeError('source failed before initialisation')
        self.ready = json.loads(line)
        if not self.ready.get('ready'):
            raise RuntimeError(str(self.ready))

    def request(self, data):
        self.process.stdin.write(canonical(data) + '\n')
        self.process.stdin.flush()
        line = self.process.stdout.readline()
        if not line:
            raise RuntimeError('source process exited')
        reply = json.loads(line)
        if not reply.get('ok'):
            raise RuntimeError('source rejected request: ' + str(reply))
        return reply

    def close(self):
        try:
            self.request({'op': 'quit'})
        finally:
            self.process.wait(timeout=15)


def structural_check(table):
    counts = {}
    for action in ('PROBE_X', 'PROBE_Z'):
        histogram = {}
        for phase in range(9):
            for tension in range(101):
                outputs = set()
                for goal in GOALS:
                    newphase, _, base, _ = transition(goal, phase, tension, action)
                    outputs.add((EMISSIONS.index(base) + table[GOALS.index(goal)][newphase]) % 5)
                histogram[len(outputs)] = histogram.get(len(outputs), 0) + 1
        counts[action] = histogram
        if min(histogram) < 3:
            raise ValueError('predeclared structural diversity failed')
    return counts


def train_baseline(table):
    rng = random.Random(730702)
    baseline = ShortWindowBaseline(strength=5.0)
    for _ in range(600):
        one(rng, table, True, baseline, 2)
    return baseline


def replay(secret, frames, locks, table, commitment):
    if digest(secret) != commitment or len(frames) != 16 or len(locks) != 16:
        raise ValueError('source commitment or frame count failed')
    state = OpaqueCyclicSource(seed=secret['source_seed'], active_goal=secret['goal_before'],
                               jevon_drive=table, emission_offset=secret['emission_offset'])
    for t, (f, lock) in enumerate(zip(frames, locks)):
        if t == secret['rupture_turn']:
            state.set_goal(secret['goal_after'])
        if f['turn'] != t or f['lock_sha256'] != lock['sha256']:
            raise ValueError('source did not use the sealed forecast')
        for action in ('PROBE_X', 'PROBE_Z'):
            alternate = state.clone().step(action)
            if alternate != f['alternatives'][action]['emission']:
                raise ValueError('alternative source replay failed')
        actual = state.step(lock['data']['action'])
        if actual != f['actual']['emission']:
            raise ValueError('source response replay failed')


def run_case(source, journal, baseline, table, index):
    case = 'preflight-%03d' % index
    init = source.request({'op': 'init', 'case_id': case})
    journal.add('source_commitment', case, init)
    oracle = ExactCyclicObserver(jevon_drive=table, emission_offsets=(0, 1))
    history, locks = [], []
    for t in range(16):
        action = select(oracle, 0.0)
        predictions = {a: {'ideal': oracle.forecast(a), 'short_window': baseline.predict(history, a)}
                       for a in ('PROBE_X', 'PROBE_Z')}
        data = {'turn': t, 'action': action, 'ideal_goal': oracle.goal_probabilities(),
                'alternative_predictions': predictions}
        lock_hash = journal.add('prediction_lock', case, data)
        locks.append({'data': data, 'sha256': lock_hash})
        response = source.request({'op': 'step', 'turn': t, 'action': action, 'lock_sha256': lock_hash})
        if response['lock_sha256'] != lock_hash or response['action'] != action:
            raise ValueError('source response did not match its lock')
        journal.add('source_response', case, response)
        oracle.observe(action, response['emission'])
        history.append((action, response['emission']))
    reveal = source.request({'op': 'reveal'})
    journal.add('source_reveal', case, reveal)
    secret, frames = reveal['private'], reveal['frames']
    replay(secret, frames, locks, table, init['commitment'])
    offset = 1 if index % 2 == 0 else 2
    t = secret['rupture_turn'] + 1 + offset
    chosen = 'PROBE_X' if offset == 1 else 'PROBE_Z'
    if chosen == locks[t]['data']['action']:
        chosen = 'PROBE_Z' if chosen == 'PROBE_X' else 'PROBE_X'
    target = frames[t]['alternatives'][chosen]['emission']
    pred = locks[t]['data']['alternative_predictions'][chosen]
    truth = secret['goal_after']
    result = {'case_id': case, 'offset': offset, 'target_turn': t, 'probe': chosen,
              'truth_emission': target, 'ideal_goal_correct': top(locks[t]['data']['ideal_goal']) == truth,
              'ideal_response_correct': top(pred['ideal']) == target,
              'short_window_correct': top(pred['short_window']) == target,
              'ideal_two_consecutive_goal_correct':
                  top(locks[t - 1]['data']['ideal_goal']) == truth and top(locks[t]['data']['ideal_goal']) == truth}
    journal.add('scored', case, result)
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', required=True)
    parser.add_argument('--n', type=int, default=48)
    args = parser.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=False)
    table_data = json.loads((HERE / 'jevon_drive_table.json').read_text())
    table = table_data['drive_by_goal_and_phase']
    structures = structural_check(table)
    baseline = train_baseline(table)
    model = baseline.serialise()
    (out / 'short_window.json').write_text(canonical(model) + '\n')
    journal = Journal(out / 'journal.jsonl')
    source = None
    try:
        journal.add('protocol', None, {'n': args.n, 'training_sessions': 600,
                    'baseline_sha256': digest(model), 'structural_check': structures})
        source = Source()
        journal.add('source_ready', None, source.ready)
        cases = [run_case(source, journal, baseline, table, i) for i in range(args.n)]
        n = len(cases)
        rate = lambda k: sum(x[k] for x in cases) / n
        result = {'n': n, 'complete': n == 48, 'ideal_goal_accuracy': rate('ideal_goal_correct'),
                  'ideal_response_accuracy': rate('ideal_response_correct'),
                  'short_window_response_accuracy': rate('short_window_correct'),
                  'two_consecutive_goal_accuracy': rate('ideal_two_consecutive_goal_correct'),
                  'structural_check': structures, 'baseline_sha256': digest(model),
                  'source_model_sha256': source.ready['source_model_sha256'],
                  'source_choices_verified': source.ready['verified_goal_phase_choices'],
                  'case_results': cases}
        result['gate_pass'] = (result['complete'] and result['ideal_goal_accuracy'] >= .90 and
                               result['ideal_response_accuracy'] >= .90 and
                               .45 <= result['short_window_response_accuracy'] <= .65)
        journal.add('summary', None, result)
        (out / 'SUMMARY.json').write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
        print(json.dumps({k: v for k, v in result.items() if k != 'case_results'}, indent=2), flush=True)
        if not result['gate_pass']:
            raise SystemExit('preflight gate did not pass; evaluation is not authorised by the protocol')
    finally:
        if source is not None:
            source.close()
        journal.close()


if __name__ == '__main__':
    main()
