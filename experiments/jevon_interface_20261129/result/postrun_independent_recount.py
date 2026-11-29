"""Recount saved study records without importing the study analysis module."""
import collections
import json
import sys
from pathlib import Path
from scipy.stats import binomtest


def winner(p):
    return sorted(p, key=lambda k: (-p[k], k))[0]


def main(folder):
    folder = Path(folder)
    records = collections.defaultdict(list)
    for line in (folder / 'journal.jsonl').read_text().splitlines():
        event = json.loads(line)
        if event.get('case_id'):
            records[event['case_id']].append(event)
    arms = ('amelia_numogram', 'matched_linguistic', 'history_maze', 'intervention_only')
    bits = {arm: [] for arm in arms}
    goals = {arm: [] for arm in arms}
    alternatives = {arm: [] for arm in arms}
    counts = collections.Counter()
    failures = collections.Counter()
    pair_different = source_route = mesh_route = mesh_scores = admitted = 0
    for case_id, events in records.items():
        if not case_id.startswith('evaluation-'):
            continue
        counts['attempted'] += 1
        kinds = {e['kind']: e['data'] for e in events if e['kind'] != 'interaction'}
        if 'outcome_and_reveal' not in kinds:
            failures[kinds.get('incomplete', {}).get('reason', 'unresolved')] += 1
            continue
        counts['complete'] += 1
        lock = kinds['prediction_lock']['payload']['forecasts']
        truth = kinds['outcome_and_reveal']
        counts['goal_' + truth['truth_goal']] += 1
        pair_different += int(truth['truth_response'] != truth['alt_response'])
        final = truth['final_receiver']
        admitted += int(any(x['eventId'] == final['event_id'] and x['applied'] and x['disposition'] == 'ATTEND'
                            for x in final['transition']['decisions']))
        for e in events:
            if e['kind'] != 'interaction':
                continue
            d = e['data']['local_counterfactual']
            source_route += int(d['active_destination'] != d['neutral_destination'])
            mesh_route += int(d['active_destination'] != d['aq_only_destination'])
            mesh_scores += int(d['max_gate_score_delta_vs_aq_only'] > 1e-12)
            counts['history_steps'] += 1
        for arm in arms:
            f = lock[arm]
            bits[arm].append(int(winner(f['response_probabilities']) == truth['truth_response']))
            goals[arm].append(int(winner(f['goal_probabilities']) == truth['truth_goal']))
            alternatives[arm].append(int(winner(f['alternative_response_probabilities']) == truth['alt_response']))
    result = json.loads((folder / 'RESULT.json').read_text())
    if counts['complete'] != result['n']:
        raise ValueError('evaluation count disagrees')
    for arm in arms:
        expected = result['arms'][arm]
        if (sum(bits[arm]), sum(goals[arm]), sum(alternatives[arm])) != (
                expected['response_correct'], expected['goal_correct'], expected['alternative_correct']):
            raise ValueError('arm totals disagree: ' + arm)
    wins = sum(a == 1 and b == 0 for a, b in zip(bits[arms[0]], bits[arms[1]]))
    losses = sum(a == 0 and b == 1 for a, b in zip(bits[arms[0]], bits[arms[1]]))
    p = float(binomtest(wins, wins + losses).pvalue) if wins + losses else 1.0
    paired = result['paired_comparison']
    if (wins, losses) != (paired['wins'], paired['losses']) or abs(p - paired['exact_mcnemar_p']) > 1e-12:
        raise ValueError('paired comparison disagrees')
    if (source_route, mesh_route, mesh_scores, pair_different, admitted) != (
            result['local_source_route_changes'], result['local_mesh_route_changes_vs_aq'],
            result['local_mesh_gate_score_changes_vs_aq'], result['source_distinct_responses'], result['final_admitted']):
        raise ValueError('source or Numogram counterfactual count disagrees')
    return {'status': 'PASS', 'evaluation': dict(counts), 'excluded_or_incomplete_reasons': dict(failures),
            'source_different_primary_vs_alternative': pair_different,
            'source_input_route_changes': source_route, 'mesh_route_changes_vs_aq': mesh_route,
            'mesh_gate_score_changes_vs_aq': mesh_scores, 'final_encounters_admitted': admitted,
            'paired_wins': wins, 'paired_losses': losses, 'exact_mcnemar_p': p,
            'limitation': 'Independent recount of saved records, not an independent experimental replication.'}


if __name__ == '__main__':
    print(json.dumps(main(sys.argv[1]), indent=2, sort_keys=True))
