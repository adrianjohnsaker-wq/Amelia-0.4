"""Paired early forecasts and independently acting source branches."""
import argparse
import copy
import json
from pathlib import Path

from development_adaptive import select, top
from exact_filter import ExactCyclicObserver
from opaque_source import GOALS, OpaqueCyclicSource
from preflight import Journal, Source, digest, replay
from readers07 import ARMS, NUMOGRAM, choose, compile_models, event_receive, new_context, predict
from short_baseline import ShortWindowBaseline

HERE = Path(__file__).resolve().parent


def snapshot(state):
    return {'phase': state.phase, 'prev_phase': state.prev_phase,
            'tension_hundredths': state.tension, 'goal': state.active_goal,
            'turn': state.turn, 'emission_offset': state.emission_offset}


def brief(trace):
    if trace is None: return None
    t = trace['transition']
    return {'input_zone': trace['input_zone'], 'from_zone': t['from_zone'], 'to_zone': t['to_zone'],
            'gate': t['selected_gate_id'], 'mesh_serial': trace['mesh_serial'],
            'gain': trace['gain_event'], 'recovery_ticks': trace['recovery_ticks'], 'admitted': trace['admitted']}


def replay_branches(secret, frames, origins, branch_locks, branches, table):
    initial = OpaqueCyclicSource(seed=secret['source_seed'], active_goal=secret['goal_before'],
                                jevon_drive=table, emission_offset=secret['emission_offset'])
    by_turn = {}
    for t, frame in enumerate(frames):
        if t in origins: by_turn[t] = initial.clone()
        if t == secret['rupture_turn']: initial.set_goal(secret['goal_after'])
        if initial.step(frame['actual']['action']) != frame['actual']['emission']:
            raise ValueError('main trajectory cannot reconstruct fork origin')
    for t, start in by_turn.items():
        released = branches[str(t)]
        if snapshot(start) != released['origin'] or digest({'origin': snapshot(start), 'salt': secret['salt']}) != origins[t]:
            raise ValueError('fork did not start from the committed shared source state')
        for arm in ARMS:
            state = start.clone()
            trace = released['traces'][arm]
            if len(trace) != 5: raise ValueError('incomplete active branch')
            for i, frame in enumerate(trace):
                state.set_goal(secret['goal_before'] if state.turn < secret['rupture_turn'] else secret['goal_after'])
                lock = branch_locks[(t, arm, i)]
                if frame['lock_sha256'] != lock['sha256'] or frame['action'] != lock['data']['action']:
                    raise ValueError('branch source action was not locked')
                if snapshot(state) != frame['before'] or state.step(frame['action']) != frame['emission']:
                    raise ValueError('active source branch failed replay')


def active_fork(source, journal, case, turn, contexts, models, branch_locks, origins):
    fork = source.request({'op': 'fork', 'turn': turn, 'arms': list(ARMS)})
    origins[turn] = fork['origin_commitment']
    journal.add('fork_commitment', case, fork)
    for arm in ARMS:
        ctx = copy.deepcopy(contexts[arm])
        for step in range(5):
            action, policy = choose(ctx, models[arm]) if step < 4 else ('PROBE_Z', {'fixed_final_probe': True})
            goal, response, _ = predict(ctx, action, models[arm])
            data = {'fork_turn': turn, 'arm': arm, 'step': step, 'action': action,
                    'goal_probabilities': goal, 'response_probabilities': response, 'policy': policy}
            h = journal.add('branch_prediction_lock', case, data)
            branch_locks[(turn, arm, step)] = {'data': data, 'sha256': h}
            actual = source.request({'op': 'branch_step', 'fork_turn': turn, 'arm': arm,
                                     'action': action, 'lock_sha256': h})
            journal.add('branch_response', case, {'fork_turn': turn, 'arm': arm, 'step': step, **actual})
            trace = event_receive(ctx, action, actual['emission'], response,
                                  case + '-fork%d' % turn, step)
            if trace is not None:
                journal.add('branch_admission', case, {'fork_turn': turn, 'arm': arm, 'step': step, **brief(trace)})


def interaction(source, journal, fitted, baseline, table, index):
    case = 'evaluation-%05d' % index
    init = source.request({'op': 'init', 'case_id': case})
    journal.add('source_commitment', case, init)
    oracle = ExactCyclicObserver(jevon_drive=table, emission_offsets=(0, 1))
    contexts = {arm: new_context(arm, (1, 2, 4, 5, 7, 8)[index % 6]) for arm in ARMS}
    history, locks, branch_locks, origins, diagnostics = [], [], {}, {}, []
    for turn in range(16):
        action = select(oracle, 0.0)
        predictions = {}
        for arm, ctx in contexts.items():
            goal, actual, _ = predict(ctx, action, fitted[arm])
            alt = {p: predict(ctx, p, fitted[arm])[1] for p in ('PROBE_X', 'PROBE_Z')}
            proposal, details = choose(ctx, fitted[arm])
            predictions[arm] = {'goal': goal, 'actual': actual, 'alternatives': alt,
                                'proposal': proposal, 'proposal_details': details}
        data = {'turn': turn, 'action': action, 'readers': predictions,
                'ideal_goal': oracle.goal_probabilities(),
                'ideal_alternatives': {p: oracle.forecast(p) for p in ('PROBE_X', 'PROBE_Z')},
                'short_alternatives': {p: baseline.predict(history, p) for p in ('PROBE_X', 'PROBE_Z')}}
        h = journal.add('prediction_lock', case, data)
        locks.append({'data': data, 'sha256': h})
        if 9 <= turn <= 14:
            active_fork(source, journal, case, turn, contexts, fitted, branch_locks, origins)
        got = source.request({'op': 'step', 'turn': turn, 'action': action, 'lock_sha256': h})
        journal.add('source_response', case, got)
        response = got['emission']
        prior_dynamic = copy.deepcopy(contexts['dynamic'])
        prior_dynamic['kind'] = 'no_mesh'
        prior_dynamic['gain'] = None
        local = event_receive(prior_dynamic, action, response, predictions['dynamic']['actual'], case + '-local', turn)
        traces = {arm: event_receive(ctx, action, response, predictions[arm]['actual'], case, turn)
                  for arm, ctx in contexts.items()}
        traces_brief = {arm: brief(v) for arm, v in traces.items() if v is not None}
        local_shift = traces['dynamic']['transition']['to_zone'] != local['transition']['to_zone']
        diagnostics.append({'turn': turn, 'traces': traces_brief, 'dynamic_vs_no_mesh_local_route_shift': local_shift})
        journal.add('source_admissions', case, diagnostics[-1])
        oracle.observe(action, response)
        history.append((action, response))
    reveal = source.request({'op': 'reveal'})
    journal.add('source_reveal', case, reveal)
    secret, frames = reveal['private'], reveal['frames']
    replay(secret, frames, locks, table, init['commitment'])
    replay_branches(secret, frames, origins, branch_locks, reveal['branches'], table)
    offset = 1 if index % 2 == 0 else 2
    t = secret['rupture_turn'] + 1 + offset
    alt = 'PROBE_X' if offset == 1 else 'PROBE_Z'
    if alt == locks[t]['data']['action']: alt = 'PROBE_Z' if alt == 'PROBE_X' else 'PROBE_X'
    answer = frames[t]['alternatives'][alt]['emission']
    matched = {}
    for arm in ARMS:
        p = locks[t]['data']['readers'][arm]
        matched[arm] = {'response_correct': top(p['alternatives'][alt]) == answer,
                        'goal_correct': top(p['goal']) == secret['goal_after'],
                        'response_probability': p['alternatives'][alt][answer]}
    fork_turn = secret['rupture_turn'] + 2
    active = {}
    for arm in ARMS:
        f = branch_locks[(fork_turn, arm, 4)]['data']
        target = reveal['branches'][str(fork_turn)]['traces'][arm][4]['emission']
        interventions = [branch_locks[(fork_turn, arm, i)]['data']['action'] for i in range(4)]
        active[arm] = {'response_correct': top(f['response_probabilities']) == target,
                       'goal_correct': top(f['goal_probabilities']) == secret['goal_after'],
                       'response_probability': f['response_probabilities'][target],
                       'interventions': interventions, 'final_emission': target}
    result = {'case_id': case, 'matched_offset': offset, 'matched_turn': t, 'matched_probe': alt,
              'matched_true_response': answer, 'matched': matched, 'active_fork_turn': fork_turn,
              'active': active, 'ideal_correct': top(locks[t]['data']['ideal_alternatives'][alt]) == answer,
              'short_correct': top(locks[t]['data']['short_alternatives'][alt]) == answer,
              'local_route_shifts': sum(d['dynamic_vs_no_mesh_local_route_shift'] for d in diagnostics),
              'admissions': {arm: sum(d['traces'][arm]['admitted'] for d in diagnostics) for arm in NUMOGRAM},
              'proposals_differ_from_dynamic': {arm: sum(d['data']['readers'][arm]['proposal'] !=
                  d['data']['readers']['dynamic']['proposal'] for d in locks) for arm in ARMS if arm != 'dynamic'}}
    journal.add('scored', case, result)
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--models', required=True)
    p.add_argument('--baseline', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--n', type=int, default=20)
    p.add_argument('--offset', type=int, default=0)
    a = p.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=False)
    model_data = json.loads(Path(a.models).read_text())
    claimed = model_data.pop('model_sha256')
    if digest(model_data) != claimed or set(model_data['arms']) != set(ARMS):
        raise ValueError('frozen model identity failed')
    fitted = compile_models(model_data['arms'])
    baseline = ShortWindowBaseline.from_json(json.loads(Path(a.baseline).read_text()))
    table = json.loads((HERE / 'jevon_drive_table.json').read_text())['drive_by_goal_and_phase']
    journal = Journal(out / 'journal.jsonl')
    source = None
    try:
        journal.add('protocol', None, {'n': a.n, 'offset': a.offset, 'model_sha256': claimed,
                                       'baseline_sha256': digest(baseline.serialise())})
        source = Source()
        journal.add('source_ready', None, source.ready)
        cases = [interaction(source, journal, fitted, baseline, table, a.offset + i) for i in range(a.n)]
        result = {'n': len(cases), 'case_results': cases, 'model_sha256': claimed,
                  'source_model_sha256': source.ready['source_model_sha256']}
        journal.add('summary', None, result)
        (out / 'SUMMARY.json').write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
        print(json.dumps({'completed': len(cases), 'offset': a.offset, 'model_sha256': claimed}), flush=True)
    finally:
        if source is not None: source.close()
        journal.close()


if __name__ == '__main__':
    main()
