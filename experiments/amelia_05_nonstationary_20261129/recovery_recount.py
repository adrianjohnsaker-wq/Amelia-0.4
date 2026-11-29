"""Independently recount the governed-recovery evaluation journals."""
import collections
import gzip
import json
import math
import random
import sys
from pathlib import Path

root = Path(sys.argv[1])
report = json.loads((root / 'final/RESULT.json').read_text())
patterns = ('full', 'no_mesh', 'linguistic', 'history_full', 'history_recent')
final_alt = {k: [] for k in patterns + ('intervention_geometry',)}
cases = []
for folder in sorted(root.glob('ns-eval-*')):
    grouped = collections.defaultdict(lambda: {'frames': [], 'locks': []})
    with gzip.open(folder / 'journal.jsonl.gz', 'rt') as file:
        for line in file:
            event = json.loads(line)
            if event['case_id'] is None:
                continue
            record = grouped[event['case_id']]
            if event['kind'] == 'processed':
                record['frames'].append(event['data'])
            elif event['kind'] == 'forecast_lock':
                record['locks'].append(event['data']['payload'])
            elif event['kind'] == 'source_reveal':
                record['reveal'] = event['data']
            elif event['kind'] == 'completed':
                record['complete'] = True
                record['case_id'] = event['case_id']
    cases.extend(c for c in grouped.values() if c.get('complete'))

if len(cases) != 80:
    raise SystemExit('Expected 80 unique completed cases')
assert len({c['case_id'] for c in cases}) == 80

def top(probs):
    return sorted(probs, key=lambda k: (-probs[k], k))[0]

times = {k: [] for k in patterns}
counts = {k: collections.Counter() for k in patterns}
mesh_post = collections.Counter()
mesh_all = collections.Counter()
interventions = collections.Counter()
admission = collections.Counter()
shift_error_table = collections.Counter()
surprise_change = []
examples = []
for c in cases:
    frames = c['frames']
    assert len(frames) == 20
    assert len(c['locks']) == 20
    shifts = sum(f['full_mesh_route_shift'] for f in frames)
    mesh_all['route_shifts'] += shifts
    mesh_all['turns'] += len(frames)
    mesh_all['sessions_with_route_shift'] += shifts > 0
    offered = {f['full_transition']['event_id'] for f in frames}
    applied = set()
    for f in frames:
        transition = f['full_transition']
        admission['offered'] += 1
        admission['applied_immediately'] += transition['admitted'] and not transition['recovery']
        admission['recovery_events'] += bool(transition['recovery'])
        admission['recovery_ticks'] += len(transition['recovery'])
        for decision in transition['transition']['decisions']:
            if decision['applied']:
                applied.add(decision['eventId'])
    admission['applied_by_end_of_session'] += len(offered & applied)
    admission['not_applied_by_end_of_session'] += len(offered - applied)
    admission['queue_items_at_session_end'] += frames[-1]['full_transition']['transition']['queue_length']
    for lock in c['locks']:
        information = lock['action_information_gain']['full']
        interventions['turns'] += 1
        interventions['multiple_eligible_actions'] += len(information) > 1
        interventions['any_expected_information_gain_over_1e-8'] += max(information.values()) > 1e-8
        ordered = sorted(information.values(), reverse=True)
        interventions['best_exceeds_second_by_1e-8'] += len(ordered) > 1 and ordered[0] - ordered[1] > 1e-8
    private = c['reveal']['private']
    switch = private['rupture_turn']
    old, new = 'G%d' % private['goal_before'], 'G%d' % private['goal_after']
    for arm in patterns:
        predictions = [top(f['matched_predictions'][arm]['goal_probabilities']) for f in frames]
        recovery = 9
        censored = True
        for offset in range(1, 9):
            if predictions[switch + offset - 1:switch + offset + 1] == [new, new]:
                recovery, censored = offset + 1, False
                break
        times[arm].append(recovery)
        counts[arm]['censored'] += int(censored)
        for f in frames[:switch]:
            counts[arm]['pre_response_total'] += 1
            counts[arm]['pre_response_correct'] += top(f['matched_predictions'][arm]['response_probabilities']) == f['responses']['full']['response']
        for f in frames[switch:switch+9]:
            counts[arm]['post_goal_total'] += 1
            counts[arm]['post_goal_correct'] += top(f['matched_predictions'][arm]['goal_probabilities']) == new
            counts[arm]['post_response_total'] += 1
            counts[arm]['post_response_correct'] += top(f['matched_predictions'][arm]['response_probabilities']) == f['responses']['full']['response']
    for f in frames[switch:switch+9]:
        mesh_post['post_turns'] += 1
        mesh_post['post_route_shifts'] += f['full_mesh_route_shift']
        wrong = top(f['matched_predictions']['full']['response_probabilities']) != f['responses']['full']['response']
        shift_error_table[(int(f['full_mesh_route_shift']), int(wrong))] += 1
    def full_surprise(f):
        probability = f['matched_predictions']['full']['response_probabilities'][f['responses']['full']['response']]
        return -math.log2(max(probability, 1e-12))
    surprise_change.append(sum(full_surprise(f) for f in frames[switch:switch+3])/3 -
                           sum(full_surprise(f) for f in frames[switch-3:switch])/3)
    f = frames[19]
    alt = f['responses'].get('full_alternative')
    if alt:
        for arm in final_alt:
            final_alt[arm].append(int(top(f['matched_predictions'][arm]['alternative_response_probabilities']) == alt['response']))
    if alt and alt['response'] != f['responses']['full']['response'] and top(f['matched_predictions']['full']['alternative_response_probabilities']) == alt['response']:
        for t in range(switch+1, min(switch+9, 20)):
            current = top(frames[t]['matched_predictions']['full']['goal_probabilities'])
            earlier = top(frames[switch]['matched_predictions']['full']['goal_probabilities'])
            if current == new and current != earlier:
                examples.append({'case': c['case_id'], 'switch_turn_zero_based': switch,
                                 'true_goal_before': old, 'true_goal_after': new,
                                 'rows': [{'turn_zero_based': i,
                                           'hypothesis': frames[i]['matched_predictions']['full']['interpretation'],
                                           'intervention': frames[i]['actions']['full'],
                                           'predicted_response': top(frames[i]['matched_predictions']['full']['response_probabilities']),
                                           'actual_response': frames[i]['responses']['full']['response'],
                                           'mesh_route_shift': frames[i]['full_mesh_route_shift']}
                                          for i in range(max(switch, t-1), min(t+2,20))],
                                 'final_alt_intervention': f['alternative'],
                                 'final_alt_predicted_response': top(f['matched_predictions']['full']['alternative_response_probabilities']),
                                 'final_alt_actual_response': alt['response'],
                                 'final_actual_chosen_intervention': f['actions']['full'],
                                 'final_actual_chosen_response': f['responses']['full']['response']})
                break
for arm in patterns:
    original = report['matched_input'][arm]
    assert abs(sum(times[arm])/80 - original['restricted_mean_recovery_turns']) < 1e-10
    assert counts[arm]['censored'] == original['censored_at_9']
    for src,dst in [('pre_response_correct','pre_response_correct'),('pre_response_total','pre_response_total'),
                    ('post_goal_correct','post9_goal_correct'),('post_goal_total','post9_goal_total'),
                    ('post_response_correct','post9_response_correct'),('post_response_total','post9_response_total')]:
        assert counts[arm][src] == original[dst], (arm, src)
rng = random.Random(20511)
boots = sorted(sum(surprise_change[rng.randrange(80)] for _ in range(80))/80 for _ in range(5000))
used_in_rehearsal = set()
fresh_indices = [i for i, c in enumerate(cases) if c['case_id'] not in used_in_rehearsal]
fresh_comparisons = {}
for arm in ('no_mesh', 'linguistic'):
    diffs = [times['full'][i] - times[arm][i] for i in fresh_indices]
    sampler = random.Random(50800 + len(arm))
    draws = sorted(sum(diffs[sampler.randrange(len(diffs))] for _ in diffs)/len(diffs) for _ in range(5000))
    fresh_comparisons['full_minus_' + arm] = {'mean_turn_difference': sum(diffs)/len(diffs),
                                               'paired_session_bootstrap_95_ci': [draws[124], draws[4874]]}
final_alt_comparisons = {}
for arm in final_alt:
    if arm == 'full':
        continue
    a, b = final_alt['full'], final_alt[arm]
    diffs = [x-y for x,y in zip(a,b)]
    wins = sum(x == 1 and y == 0 for x,y in zip(a,b))
    losses = sum(x == 0 and y == 1 for x,y in zip(a,b))
    ndiscordant = wins + losses
    p = min(1.0, 2 * sum(math.comb(ndiscordant, i) for i in range(min(wins,losses)+1)) / 2**ndiscordant)
    sampler = random.Random(70900 + len(arm))
    draws = sorted(sum(diffs[sampler.randrange(len(diffs))] for _ in diffs)/len(diffs) for _ in range(5000))
    final_alt_comparisons['full_minus_' + arm] = {'full_correct': sum(a), 'comparison_correct':sum(b),
         'n':len(a), 'difference':sum(diffs)/len(diffs), 'paired_session_bootstrap_95_ci':[draws[124],draws[4874]],
         'discordant_full_only':wins, 'discordant_comparator_only':losses, 'mcnemar_exact_two_sided_p_unadjusted':p}
out = {'status': 'PASS', 'sessions': len(cases), 'matched_recount': {a:{'restricted_mean_recovery_turns':sum(times[a])/80,**counts[a]} for a in patterns},
       'mesh_post': dict(mesh_post),
       'mesh_all': dict(mesh_all), 'intervention_policy_diagnostics': dict(interventions), 'source_event_admission': dict(admission),
       'posthoc_matched_full_prediction_error_vs_mesh_shift': {'table': {'shift%d_wrong%d' % k: shift_error_table[k] for k in ((0,0),(0,1),(1,0),(1,1))},
           'definition': 'Actual full-reader response forecast error, followed by same-turn Mesh route comparison; observational and post hoc.'},
       'posthoc_full_reader_response_surprise_post3_minus_pre3_bits': {'mean': sum(surprise_change)/80,
           'paired_session_bootstrap_95_ci': [boots[124], boots[4874]],
           'definition': 'Negative log2 of the locked full-reader probability assigned to the observed response; post hoc.'},
       'posthoc_layout_sensitivity': {'n': len(fresh_indices), 'excluded_rehearsal_case_ids': sorted(used_in_rehearsal.intersection(c['case_id'] for c in cases)),
                                                    'comparisons': fresh_comparisons},
       'posthoc_final_alternative_paired_comparisons': final_alt_comparisons,
       'selected_illustrative_case': examples[0] if examples else None,
       'illustrative_case_selection': 'First case where the matched full reader changed to the correct post-switch goal and also correctly predicted a different final counterfactual response; deliberately illustrative, not representative.'}
print(json.dumps(out, indent=2))
