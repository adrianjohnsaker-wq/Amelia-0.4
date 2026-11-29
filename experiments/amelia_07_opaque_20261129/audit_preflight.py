"""Recompute the sealed preflight from the saved public and source records."""
import argparse
import collections
import json
from pathlib import Path
from development_adaptive import select, top
from exact_filter import ExactCyclicObserver
from preflight import digest, replay, structural_check
from short_baseline import ShortWindowBaseline

HERE = Path(__file__).resolve().parent


def near_dict(a, b):
    return set(a) == set(b) and all(abs(a[k] - b[k]) < 1e-10 for k in a)


def audit(folder):
    model_data = json.loads((folder / 'short_window.json').read_text())
    baseline = ShortWindowBaseline.from_json(model_data)
    table = json.loads((HERE / 'jevon_drive_table.json').read_text())['drive_by_goal_and_phase']
    cases = collections.defaultdict(lambda: {'locks': [], 'responses': []})
    previous = '0' * 64
    with (folder / 'journal.jsonl').open() as stream:
        for i, line in enumerate(stream):
            e = json.loads(line)
            supplied = e.pop('sha256')
            if e['sequence'] != i or e['previous'] != previous or digest(e) != supplied:
                raise ValueError('broken journal hash chain')
            previous = supplied
            case = e['case_id']
            kind = e['kind']
            if case is None:
                if kind == 'protocol' and e['data']['baseline_sha256'] != digest(model_data):
                    raise ValueError('baseline hash mismatch')
                continue
            c = cases[case]
            if kind == 'source_commitment': c['commitment'] = e['data']['commitment']
            elif kind == 'prediction_lock':
                if len(c['locks']) != len(c['responses']): raise ValueError('prediction lock order')
                c['locks'].append({'data': e['data'], 'sha256': supplied})
            elif kind == 'source_response':
                if len(c['locks']) != len(c['responses']) + 1: raise ValueError('response before lock')
                c['responses'].append(e['data'])
            elif kind == 'source_reveal': c['reveal'] = e['data']
            elif kind == 'scored': c['result'] = e['data']
    aggregate = []
    for case, c in sorted(cases.items()):
        if not all(k in c for k in ('commitment', 'reveal', 'result')):
            raise ValueError('incomplete case ' + case)
        secret = c['reveal']['private']
        frames = c['reveal']['frames']
        replay(secret, frames, c['locks'], table, c['commitment'])
        f = ExactCyclicObserver(jevon_drive=table, emission_offsets=(0, 1))
        history = []
        for t, (lock, response) in enumerate(zip(c['locks'], c['responses'])):
            d = lock['data']
            if (d['turn'] != t or d['action'] != select(f, 0.0) or
                    not near_dict(d['ideal_goal'], f.goal_probabilities())):
                raise ValueError('incorrect pre-response ideal state')
            for action in ('PROBE_X', 'PROBE_Z'):
                if not near_dict(d['alternative_predictions'][action]['ideal'], f.forecast(action)):
                    raise ValueError('ideal prediction mismatch')
                if not near_dict(d['alternative_predictions'][action]['short_window'], baseline.predict(history, action)):
                    raise ValueError('baseline prediction mismatch')
            if response['emission'] != frames[t]['actual']['emission']:
                raise ValueError('public response does not match source reveal')
            f.observe(d['action'], response['emission'])
            history.append((d['action'], response['emission']))
        index = int(case.rsplit('-', 1)[1])
        offset = 1 if index % 2 == 0 else 2
        t = secret['rupture_turn'] + 1 + offset
        action = 'PROBE_X' if offset == 1 else 'PROBE_Z'
        if action == c['locks'][t]['data']['action']:
            action = 'PROBE_Z' if action == 'PROBE_X' else 'PROBE_X'
        target = frames[t]['alternatives'][action]['emission']
        pred = c['locks'][t]['data']['alternative_predictions'][action]
        truth = secret['goal_after']
        independently_scored = {
            'ideal_goal_correct': top(c['locks'][t]['data']['ideal_goal']) == truth,
            'ideal_response_correct': top(pred['ideal']) == target,
            'short_window_correct': top(pred['short_window']) == target,
            'ideal_two_consecutive_goal_correct':
                top(c['locks'][t - 1]['data']['ideal_goal']) == truth and
                top(c['locks'][t]['data']['ideal_goal']) == truth}
        if any(c['result'][k] != v for k, v in independently_scored.items()):
            raise ValueError('reported score does not match locked predictions')
        aggregate.append(independently_scored)
    n = len(aggregate)
    if n != 48: raise ValueError('expected all 48 preflight sessions')
    counts = {k: sum(x[k] for x in aggregate) for k in aggregate[0]}
    passed = (counts['ideal_goal_correct'] / n >= .90 and counts['ideal_response_correct'] / n >= .90
              and .45 <= counts['short_window_correct'] / n <= .65)
    reported = json.loads((folder / 'SUMMARY.json').read_text())
    if reported['gate_pass'] != passed: raise ValueError('reported gate disagrees with recount')
    return {'status': 'PASS', 'n': n, 'counts': counts, 'gate_pass': passed,
            'structural_check': structural_check(table), 'last_journal_sha256': previous}


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('folder')
    a = p.parse_args()
    print(json.dumps(audit(Path(a.folder)), indent=2, sort_keys=True))
