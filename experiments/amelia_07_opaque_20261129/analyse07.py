"""Paired session-level analysis of the 80 sealed cyclic-source sessions."""
import argparse
import json
import math
from pathlib import Path

import numpy as np
from scipy.stats import binomtest

from readers07 import ARMS
from development_adaptive import top


def wilson(k, n):
    z = 1.959963984540054
    p = k / n
    den = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / den
    rad = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [mid - rad, mid + rad]


def paired(a, b, seed):
    a, b = np.asarray(a, dtype=int), np.asarray(b, dtype=int)
    delta = a - b
    better, worse = int(np.sum(delta > 0)), int(np.sum(delta < 0))
    p = float(binomtest(better, better + worse, .5).pvalue) if better + worse else 1.0
    rng = np.random.default_rng(seed)
    samples = rng.choice(delta, size=(10000, len(delta)), replace=True).mean(axis=1)
    return {'difference': float(delta.mean()), 'paired_session_bootstrap_95_ci': list(map(float, np.quantile(samples, [.025, .975]))),
            'dynamic_only_correct': better, 'comparator_only_correct': worse, 'mcnemar_exact_p': p}


def holm(comparisons):
    order = sorted(comparisons, key=lambda x: comparisons[x]['mcnemar_exact_p'])
    last = 0.0
    for i, key in enumerate(order):
        last = max(last, min(1.0, (len(order) - i) * comparisons[key]['mcnemar_exact_p']))
        comparisons[key]['holm_adjusted_p'] = last


def example(folder, case_id, fork_turn):
    locks, responses = {}, {}
    with (folder / 'journal.jsonl').open() as stream:
        for line in stream:
            row = json.loads(line)
            if row['case_id'] != case_id: continue
            d = row['data']
            if row['kind'] == 'branch_prediction_lock' and d['fork_turn'] == fork_turn and d['arm'] == 'dynamic':
                locks[d['step']] = d
            elif row['kind'] == 'branch_response' and d['fork_turn'] == fork_turn and d['arm'] == 'dynamic':
                responses[d['step']] = d
    if set(locks) != set(range(5)) or set(responses) != set(range(5)):
        raise ValueError('example branch incomplete')
    return [{'step': i + 1, 'intervention': locks[i]['action'],
             'interpreted_goal': top(locks[i]['goal_probabilities']),
             'goal_probability': locks[i]['goal_probabilities'][top(locks[i]['goal_probabilities'])],
             'predicted_response': top(locks[i]['response_probabilities']),
             'received_response': responses[i]['emission']} for i in range(5)]


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--shards', nargs=4, required=True)
    p.add_argument('--out', required=True)
    a = p.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=False)
    cases, model_hash, folders = [], None, {}
    for name in a.shards:
        folder = Path(name)
        audit = json.loads((folder / 'AUDIT.json').read_text())
        saved = json.loads((folder / 'SUMMARY.json').read_text())
        if audit['status'] != 'PASS' or audit['n'] != 20 or saved['n'] != 20:
            raise ValueError('missing or unaudited shard')
        if model_hash is None: model_hash = audit['model_sha256']
        if model_hash != audit['model_sha256'] or model_hash != saved['model_sha256']:
            raise ValueError('shards did not use identical frozen readers')
        for case in saved['case_results']:
            folders[case['case_id']] = folder
            cases.append(case)
    cases.sort(key=lambda x: x['case_id'])
    if [x['case_id'] for x in cases] != ['evaluation-%05d' % i for i in range(80)]:
        raise ValueError('80 unique contiguous predeclared sessions are required')
    n = len(cases)
    result = {'n': n, 'model_sha256': model_hash, 'matched': {}, 'active': {}, 'primary_paired_comparisons': {}}
    for arm in ARMS:
        for area in ('matched', 'active'):
            values = [int(x[area][arm]['response_correct']) for x in cases]
            goals = [int(x[area][arm]['goal_correct']) for x in cases]
            probs = [float(x[area][arm]['response_probability']) for x in cases]
            result[area][arm] = {'response_correct': sum(values), 'total': n,
                                 'response_accuracy': sum(values) / n, 'wilson_95_ci': wilson(sum(values), n),
                                 'goal_correct': sum(goals), 'goal_accuracy': sum(goals) / n,
                                 'mean_negative_log_probability': sum(-math.log(max(x, 1e-12)) for x in probs) / n}
    a_values = [x['matched']['dynamic']['response_correct'] for x in cases]
    for i, arm in enumerate(('linguistic', 'history_transition', 'no_mesh', 'shuffled_map')):
        result['primary_paired_comparisons'][arm] = paired(a_values, [x['matched'][arm]['response_correct'] for x in cases], 97070 + i)
    holm(result['primary_paired_comparisons'])
    result['references'] = {'ideal_response_correct': sum(x['ideal_correct'] for x in cases),
                            'short_window_response_correct': sum(x['short_correct'] for x in cases), 'total': n}
    result['by_offset'] = {}
    for offset in (1, 2):
        subset = [x for x in cases if x['matched_offset'] == offset]
        result['by_offset'][str(offset)] = {'n': len(subset), 'matched_correct':
            {arm: sum(x['matched'][arm]['response_correct'] for x in subset) for arm in ARMS}}
    result['interaction_diagnostics'] = {
        'local_dynamic_vs_no_mesh_route_shifts': sum(x['local_route_shifts'] for x in cases),
        'main_turns': n * 16,
        'admissions': {arm: sum(x['admissions'][arm] for x in cases) for arm in ('dynamic', 'fixed', 'no_mesh', 'shuffled_map')},
        'active_distinct_sequence_sessions_vs_dynamic': {arm: sum(x['active'][arm]['interventions'] !=
            x['active']['dynamic']['interventions'] for x in cases) for arm in ARMS if arm != 'dynamic'},
        'main_proposal_disagreements_vs_dynamic': {arm: sum(x['proposals_differ_from_dynamic'][arm] for x in cases)
                                                 for arm in ARMS if arm != 'dynamic'}}
    first = cases[0]
    result['example'] = {'case_id': first['case_id'], 'selection_rule': 'first session, regardless of outcome',
                         'active_fork_turn': first['active_fork_turn'],
                         'dynamic_interaction': example(folders[first['case_id']], first['case_id'], first['active_fork_turn'])}
    (out / 'RESULTS.json').write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
    (out / 'SESSION_RESULTS.json').write_text(json.dumps(cases, indent=2, sort_keys=True) + '\n')
    print(json.dumps(result, indent=2, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
