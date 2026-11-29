"""Reconstruct saved Jevon and Amelia 0.4 research-port cases after the run."""
import json
import copy
import os
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(os.environ.get('AMELIA04_ROOT', Path(__file__).resolve().parents[3])).resolve()
HERE = ROOT / 'experiments/jevon_interface_20261129'
sys.path[:0] = [str(ROOT), str(HERE), str(HERE / 'third_party/jevon')]
from envs import maze
from jevon_adapter import JevonSource, load_runner
from run import EncounterProcess, arm_vectors, choose_actions, forecasts, receiver_step, score_delta, MazeModel, canonical


def equal_probs(a, b, tol=1e-7):
    if set(a) != set(b):
        return False
    return all(abs(float(a[k]) - float(b[k])) <= tol for k in a)


def verify(folder):
    folder = Path(folder)
    fitted = json.loads((folder / 'fitted_readers.json').read_text())
    cases = defaultdict(list)
    for line in (folder / 'journal.jsonl').read_text().splitlines():
        event = json.loads(line)
        if event['case_id']:
            cases[event['case_id']].append(event)
    runner = load_runner(HERE / 'third_party/jevon/runs/jevon-final')
    completed = evals = source_interactions = counterfactual_checks = 0
    for cid, events in cases.items():
        if not any(x['kind'] == 'outcome_and_reveal' for x in events):
            continue
        by_kind = defaultdict(list)
        for e in events:
            by_kind[e['kind']].append(e['data'])
        init = by_kind['source_commitment'][0]
        matched = by_kind['matched_initial_state'][0]
        lock = by_kind['prediction_lock'][0]['payload']
        outcome = by_kind['outcome_and_reveal'][0]
        start = tuple(init['start'])
        target = tuple(init['candidates'][outcome['truth_goal']])
        rows = init['rows']
        walls = frozenset((r, c) for r, row in enumerate(rows) for c, ch in enumerate(row) if ch == '#')
        state = maze.MazeState(size=len(rows), walls=walls, position=start, goal=target,
                               topology='loops', visited={start})
        source = JevonSource(runner, state)
        initial_zone = matched['state']['current_zone']
        active = EncounterProcess(current_zone=initial_zone)
        linguistic = EncounterProcess(current_zone=initial_zone)
        records, traces_a, traces_l = [], [], []
        model = MazeModel(rows, init['candidates'])
        position = start
        for turn, event in enumerate(by_kind['interaction']):
            history = event['history']
            chosen, _, allowed = choose_actions(model, position, active)
            if chosen != history['intervention'] or allowed != history['eligible']:
                raise ValueError(cid + ': action transducer mismatch')
            result = source.intervene(chosen)['public']
            if result != history['source_public_reply']:
                raise ValueError(cid + ': Jevon interaction mismatch')
            neutral = copy.deepcopy(active).step(input_zone=None, encounter=None)
            aq_only = receiver_step(copy.deepcopy(active), history['input_text'], 'aq', cid, turn)['transition']
            a = receiver_step(active, history['input_text'], 'aq_mesh', cid, turn)
            l = receiver_step(linguistic, history['input_text'], 'linguistic', cid, turn)
            if canonical(a) != canonical(event['active']) or canonical(l) != canonical(event['linguistic_shadow']):
                raise ValueError(cid + ': receiver transition mismatch')
            local = {'neutral_destination': neutral['to_zone'], 'aq_only_destination': aq_only['to_zone'],
                     'active_destination': a['transition']['to_zone'],
                     'max_gate_score_delta_vs_neutral': score_delta(a['transition'], neutral),
                     'max_gate_score_delta_vs_aq_only': score_delta(a['transition'], aq_only)}
            if canonical(local) != canonical(event['local_counterfactual']):
                raise ValueError(cid + ': matched counterfactual mismatch')
            counterfactual_checks += 1
            records.append(history)
            traces_a.append(a)
            traces_l.append(l)
            position = tuple(history['after'])
            source_interactions += 1
        action, alternative, _ = choose_actions(model, position, active, require_alternative=True)
        if (action, alternative) != (lock['action'], lock['alternative']):
            raise ValueError(cid + ': final action transducer mismatch')
        alt = source.clone().intervene(alternative)['public']
        primary = source.intervene(action)['public']
        if (primary['response'], alt['response']) != (outcome['truth_response'], outcome['alt_response']):
            raise ValueError(cid + ': Jevon final response mismatch')
        if cid.startswith('evaluation-'):
            num, ling = arm_vectors(active, traces_a, records, traces_l)
            case = {'rows': rows, 'candidates': init['candidates'], 'start': init['start'],
                    'history': records, 'action': action, 'alternative': alternative,
                    'num_features': num, 'ling_features': ling}
            predicted = forecasts(case, fitted)
            polluted = forecasts({**case, 'truth_goal': 'G7', 'truth_response': 'north'}, fitted)
            for arm, f in lock['forecasts'].items():
                for key in ('goal_probabilities', 'response_probabilities', 'alternative_response_probabilities'):
                    if not equal_probs(f[key], predicted[arm][key]) or not equal_probs(predicted[arm][key], polluted[arm][key]):
                        raise ValueError(cid + ': forecast replay or leakage check mismatch')
            evals += 1
        completed += 1
    return {'status': 'PASS', 'complete_cases_replayed': completed,
            'evaluation_forecasts_reconstructed': evals, 'history_source_interactions_replayed': source_interactions,
            'matched_prestate_counterfactuals_reconstructed': counterfactual_checks,
            'limitation': 'Same source and receiver implementations, re-executed locally; not an independent replication.'}


if __name__ == '__main__':
    print(json.dumps(verify(sys.argv[1]), indent=2, sort_keys=True))
