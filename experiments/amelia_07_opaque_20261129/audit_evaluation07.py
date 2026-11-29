"""Rebuild readers and source branches from the saved locked interaction."""
import argparse
import collections
import copy
import json
from pathlib import Path

from development_adaptive import select, top
from evaluate07 import replay_branches
from exact_filter import ExactCyclicObserver
from preflight import digest, replay
from readers07 import ARMS, NUMOGRAM, choose, compile_models, event_receive, new_context, predict
from short_baseline import ShortWindowBaseline

HERE = Path(__file__).resolve().parent


def near(a, b):
    return set(a) == set(b) and all(abs(float(a[k]) - float(b[k])) < 1e-8 for k in a)


def audit(folder, models_path, baseline_path, expected):
    model = json.loads(Path(models_path).read_text())
    model_hash = model.pop('model_sha256')
    if digest(model) != model_hash: raise ValueError('reader model hash mismatch')
    fitted = compile_models(model['arms'])
    baseline = ShortWindowBaseline.from_json(json.loads(Path(baseline_path).read_text()))
    table = json.loads((HERE / 'jevon_drive_table.json').read_text())['drive_by_goal_and_phase']
    cases = collections.defaultdict(list)
    previous = '0' * 64
    with (folder / 'journal.jsonl').open() as stream:
        for sequence, line in enumerate(stream):
            event = json.loads(line)
            h = event.pop('sha256')
            if event['sequence'] != sequence or event['previous'] != previous or digest(event) != h:
                raise ValueError('journal chain failed')
            previous = h
            if event['kind'] == 'protocol' and event['data']['model_sha256'] != model_hash:
                raise ValueError('protocol did not use frozen readers')
            if event['case_id'] is not None:
                cases[event['case_id']].append((event['kind'], event['data'], h))
    if len(cases) != expected: raise ValueError('missing case records')
    results = []
    for case, events in sorted(cases.items()):
        index = int(case.rsplit('-', 1)[1])
        contexts = {arm: new_context(arm, (1, 2, 4, 5, 7, 8)[index % 6]) for arm in ARMS}
        f = ExactCyclicObserver(jevon_drive=table, emission_offsets=(0, 1))
        history, locks, branch_locks, origins, branch_ctx = [], [], {}, {}, {}
        source_commitment = reveal = scored = None
        source_responses = []
        route_shifts = 0
        for kind, data, h in events:
            if kind == 'source_commitment': source_commitment = data['commitment']
            elif kind == 'prediction_lock':
                turn = len(locks)
                if len(source_responses) != turn or data['turn'] != turn or data['action'] != select(f, 0.0):
                    raise ValueError('main action or prediction lock ordering failed')
                if not near(data['ideal_goal'], f.goal_probabilities()): raise ValueError('ideal goal prediction failed')
                for probe in ('PROBE_X', 'PROBE_Z'):
                    if not near(data['ideal_alternatives'][probe], f.forecast(probe)) or not near(
                            data['short_alternatives'][probe], baseline.predict(history, probe)):
                        raise ValueError('reference prediction failed')
                for arm, ctx in contexts.items():
                    goal, actual, _ = predict(ctx, data['action'], fitted[arm])
                    p = data['readers'][arm]
                    if not near(goal, p['goal']) or not near(actual, p['actual']) or choose(ctx, fitted[arm])[0] != p['proposal']:
                        raise ValueError('matched reader forecast failed')
                    for probe in ('PROBE_X', 'PROBE_Z'):
                        if not near(p['alternatives'][probe], predict(ctx, probe, fitted[arm])[1]):
                            raise ValueError('matched alternative prediction failed')
                locks.append({'data': data, 'sha256': h})
            elif kind == 'fork_commitment':
                turn = data['turn']
                if turn != len(source_responses) or turn not in range(9, 15):
                    raise ValueError('fork time was not predeclared')
                origins[turn] = data['origin_commitment']
                for arm in ARMS: branch_ctx[(turn, arm)] = copy.deepcopy(contexts[arm])
            elif kind == 'branch_prediction_lock':
                t, arm, step = data['fork_turn'], data['arm'], data['step']
                ctx = branch_ctx[(t, arm)]
                expected_action = choose(ctx, fitted[arm])[0] if step < 4 else 'PROBE_Z'
                goal, response, _ = predict(ctx, expected_action, fitted[arm])
                if data['action'] != expected_action or not near(goal, data['goal_probabilities']) or not near(response, data['response_probabilities']):
                    raise ValueError('branch reader forecast or intervention failed')
                branch_locks[(t, arm, step)] = {'data': data, 'sha256': h}
            elif kind == 'branch_response':
                t, arm, step = data['fork_turn'], data['arm'], data['step']
                lock = branch_locks[(t, arm, step)]['data']
                if data['action'] != lock['action']: raise ValueError('branch action mismatch')
                event_receive(branch_ctx[(t, arm)], lock['action'], data['emission'], lock['response_probabilities'],
                              case + '-fork%d' % t, step)
            elif kind == 'source_response':
                turn = len(source_responses)
                lock = locks[turn]
                if data['lock_sha256'] != lock['sha256'] or data['action'] != lock['data']['action']:
                    raise ValueError('main response came without its prior lock')
                action, response = data['action'], data['emission']
                prior_dynamic = copy.deepcopy(contexts['dynamic'])
                prior_dynamic['kind'], prior_dynamic['gain'] = 'no_mesh', None
                local = event_receive(prior_dynamic, action, response, lock['data']['readers']['dynamic']['actual'], case + '-local', turn)
                traces = {arm: event_receive(ctx, action, response, lock['data']['readers'][arm]['actual'], case, turn)
                          for arm, ctx in contexts.items()}
                route_shifts += traces['dynamic']['transition']['to_zone'] != local['transition']['to_zone']
                if any(not traces[arm]['admitted'] for arm in NUMOGRAM): raise ValueError('event admission failed')
                source_responses.append(data)
                f.observe(action, response)
                history.append((action, response))
            elif kind == 'source_reveal': reveal = data
            elif kind == 'scored': scored = data
        if source_commitment is None or reveal is None or scored is None or len(locks) != 16 or len(origins) != 6:
            raise ValueError('incomplete evaluation case')
        secret, frames = reveal['private'], reveal['frames']
        replay(secret, frames, locks, table, source_commitment)
        replay_branches(secret, frames, origins, branch_locks, reveal['branches'], table)
        for t, d in enumerate(source_responses):
            if d['emission'] != frames[t]['actual']['emission']: raise ValueError('public source response mismatch')
        off = 1 if index % 2 == 0 else 2
        turn = secret['rupture_turn'] + 1 + off
        probe = 'PROBE_X' if off == 1 else 'PROBE_Z'
        if probe == locks[turn]['data']['action']: probe = 'PROBE_Z' if probe == 'PROBE_X' else 'PROBE_X'
        truth = frames[turn]['alternatives'][probe]['emission']
        for arm in ARMS:
            p = locks[turn]['data']['readers'][arm]
            m = scored['matched'][arm]
            if (m['response_correct'] != (top(p['alternatives'][probe]) == truth) or
                    m['goal_correct'] != (top(p['goal']) == secret['goal_after'])):
                raise ValueError('matched scores do not match locked predictions')
            fork_turn = secret['rupture_turn'] + 2
            active = branch_locks[(fork_turn, arm, 4)]['data']
            actual = reveal['branches'][str(fork_turn)]['traces'][arm][4]['emission']
            if (scored['active'][arm]['response_correct'] != (top(active['response_probabilities']) == actual) or
                    scored['active'][arm]['goal_correct'] != (top(active['goal_probabilities']) == secret['goal_after'])):
                raise ValueError('active scores do not match the locked branch')
        if route_shifts != scored['local_route_shifts']: raise ValueError('local mesh route recount failed')
        results.append(scored)
    saved = json.loads((folder / 'SUMMARY.json').read_text())
    if saved['case_results'] != results: raise ValueError('summary does not match independent case audit')
    return {'status': 'PASS', 'n': len(results), 'model_sha256': model_hash, 'last_journal_sha256': previous,
            'matched_response_correct': {arm: sum(x['matched'][arm]['response_correct'] for x in results) for arm in ARMS},
            'active_response_correct': {arm: sum(x['active'][arm]['response_correct'] for x in results) for arm in ARMS}}


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('folder')
    p.add_argument('--models', required=True)
    p.add_argument('--baseline', required=True)
    p.add_argument('--expected', type=int, default=20)
    a = p.parse_args()
    print(json.dumps(audit(Path(a.folder), a.models, a.baseline, a.expected), indent=2, sort_keys=True))
