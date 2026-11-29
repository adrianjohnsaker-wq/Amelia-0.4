"""Session-clustered analysis of change recovery and local Mesh effects."""
import collections
import math
import random

ARMS = ('full', 'no_mesh', 'linguistic', 'history_full', 'history_recent')
MATCHED = ARMS + ('intervention_geometry',)


def choice(p):
    return min(p, key=lambda k: (-p[k], k))


def latency(case, arm, field):
    private = case['reveal']['private']
    rupture = private['rupture_turn']
    true_goal = 'G%d' % private['goal_after']
    correct = [choice(case['frames'][rupture + i][field][arm]['goal_probabilities']) == true_goal for i in range(9)]
    for i in range(1, len(correct)):
        if correct[i - 1] and correct[i]:
            return i + 1, False
    return 9, True


def boot_mean(values, seed, nboot=5000):
    rng = random.Random(seed)
    n = len(values)
    sample = sorted(sum(values[rng.randrange(n)] for _ in range(n)) / n for _ in range(nboot))
    return [sample[int(.025 * (nboot - 1))], sample[int(.975 * (nboot - 1))]]


def paired(values_a, values_b, seed):
    differences = [a - b for a, b in zip(values_a, values_b)]
    n = len(differences)
    mean = sum(differences) / n
    ci = boot_mean(differences, seed)
    rng = random.Random(seed + 1)
    simulations = 20000
    extremes = 0
    for _ in range(simulations):
        v = sum(x * (1 if rng.randrange(2) else -1) for x in differences) / n
        extremes += abs(v) >= abs(mean) - 1e-12
    return {'mean_difference': mean, 'paired_session_bootstrap_95_ci': ci,
            'paired_sign_flip_p_two_sided': (extremes + 1) / (simulations + 1),
            'permutations': simulations, 'seed': seed}


def mi(counts):
    n = sum(counts.values())
    if not n:
        return 0.0
    total = 0.0
    for (x, y), count in counts.items():
        if not count:
            continue
        px = sum(v for (a, _), v in counts.items() if a == x)
        py = sum(v for (_, b), v in counts.items() if b == y)
        total += (count / n) * math.log2(count * n / (px * py))
    return total


def cluster_mi(session_tables, seed, nboot=2000):
    combined = sum(session_tables, collections.Counter())
    rng = random.Random(seed)
    n = len(session_tables)
    samples = []
    for _ in range(nboot):
        table = sum((session_tables[rng.randrange(n)] for _ in range(n)), collections.Counter())
        samples.append(mi(table))
    samples.sort()
    return {'empirical_mutual_information_bits': mi(combined),
            'cluster_bootstrap_95_percentile_ci': [samples[int(.025 * (nboot - 1))], samples[int(.975 * (nboot - 1))]],
            'contingency': {'shift%d_first_recovery_next%d' % k: combined[k] for k in ((0, 0), (0, 1), (1, 0), (1, 1))},
            'resampling_unit': 'session', 'bootstrap_replicates': nboot,
            'limitation': 'Exploratory observed association; the nonnegative plug-in MI can be biased upward.'}


def analyse(cases):
    n = len(cases)
    if not n:
        return {'n': 0}
    out = {'n': n, 'matched_input': {}, 'active_policy': {}, 'primary_comparisons': {},
           'source': {}, 'mesh': {}, 'screen': {}}
    match_times = {}
    for arm in MATCHED:
        times, censored, goal_bits, response_bits, pre_bits, pre_response_bits, alt_bits = [], 0, [], [], [], [], []
        for case in cases:
            secret = case['reveal']['private']
            r = secret['rupture_turn']
            t, cens = latency(case, arm, 'matched_predictions')
            times.append(t)
            censored += int(cens)
            pre_goal = 'G%d' % secret['goal_before']
            post_goal = 'G%d' % secret['goal_after']
            pre_bits.extend(choice(f['matched_predictions'][arm]['goal_probabilities']) == pre_goal for f in case['frames'][:r])
            pre_response_bits.extend(choice(f['matched_predictions'][arm]['response_probabilities']) == f['responses']['full']['response']
                                     for f in case['frames'][:r])
            for f in case['frames'][r:r + 9]:
                goal_bits.append(choice(f['matched_predictions'][arm]['goal_probabilities']) == post_goal)
                response_bits.append(choice(f['matched_predictions'][arm]['response_probabilities']) == f['responses']['full']['response'])
            final = case['frames'][19]
            if final['responses'].get('full_alternative'):
                alt_bits.append(choice(final['matched_predictions'][arm]['alternative_response_probabilities']) ==
                                final['responses']['full_alternative']['response'])
        match_times[arm] = times
        out['matched_input'][arm] = {'restricted_mean_recovery_turns': sum(times) / n,
            'censored_at_9': censored, 'pre_goal_correct': sum(pre_bits), 'pre_goal_total': len(pre_bits),
            'pre_response_correct': sum(pre_response_bits), 'pre_response_total': len(pre_response_bits),
            'post9_goal_correct': sum(goal_bits), 'post9_goal_total': len(goal_bits),
            'post9_response_correct': sum(response_bits), 'post9_response_total': len(response_bits),
            'final_alternative_correct': sum(alt_bits), 'final_alternative_total': len(alt_bits)}
    active_times = {}
    for arm in ARMS:
        times, censored, response_bits = [], 0, []
        for case in cases:
            r = case['reveal']['private']['rupture_turn']
            t, cens = latency(case, arm, 'active_predictions')
            times.append(t)
            censored += int(cens)
            for f in case['frames'][r:r + 9]:
                response_bits.append(choice(f['active_predictions'][arm]['response_probabilities']) == f['responses'][arm]['response'])
        out['active_policy'][arm] = {'restricted_mean_recovery_turns': sum(times) / n,
                                     'censored_at_9': censored,
                                     'post9_response_correct': sum(response_bits), 'post9_response_total': len(response_bits)}
        active_times[arm] = times
    out['primary_comparisons']['full_minus_no_mesh'] = paired(match_times['full'], match_times['no_mesh'], 51001)
    out['primary_comparisons']['full_minus_linguistic'] = paired(match_times['full'], match_times['linguistic'], 51002)
    out['primary_comparisons']['full_minus_history_recent'] = paired(match_times['full'], match_times['history_recent'], 51003)
    out['primary_comparisons']['full_minus_history_full'] = paired(match_times['full'], match_times['history_full'], 51004)
    keys = ('full_minus_no_mesh', 'full_minus_linguistic')
    ordered = sorted(keys, key=lambda k: out['primary_comparisons'][k]['paired_sign_flip_p_two_sided'])
    previous = 0.0
    for rank, key in enumerate(ordered):
        raw = out['primary_comparisons'][key]['paired_sign_flip_p_two_sided']
        previous = max(previous, min(1.0, (len(keys) - rank) * raw))
        out['primary_comparisons'][key]['holm_adjusted_p_two_sided'] = previous
    out['primary_comparisons']['multiplicity'] = 'Holm over no-Mesh and matched-linguistic primary contrasts; history contrasts are secondary.'
    out['active_policy_comparisons'] = {
        'full_minus_' + arm: paired(active_times['full'], active_times[arm], 53000 + i)
        for i, arm in enumerate(ARMS[1:])}
    out['active_policy_comparisons']['note'] = 'Secondary, unadjusted comparisons of different interaction trajectories in matched worlds.'
    source_changed = resistance_high = decisions = 0
    alternate_available = alternate_different = final_alternate_available = final_alternate_different = 0
    screened = divergent_at_rupture = 0
    action_differences = collections.Counter()
    public_screen_indices, divergent_indices = [], []
    session_tables, spike_diffs, surprise_diffs = [], [], []
    total_admitted = 0
    recovery_encounters = recovery_ticks = max_recovery_ticks = 0
    for case_index, case in enumerate(cases):
        secret = case['reveal']['private']
        r = secret['rupture_turn']
        true_goal = 'G%d' % secret['goal_after']
        frames = case['frames']
        for rows in case['reveal']['wrapper_trace'].values():
            for row in rows:
                decisions += 1
                resistance_high += int(row['resistance'] >= 2)
                source_changed += int(row['model_top'] != row['wrapper_choice'])
        for f in frames:
            total_admitted += int(f['full_transition']['admitted'])
            ticks = len(f['full_transition']['recovery'])
            recovery_encounters += int(ticks > 0)
            recovery_ticks += ticks
            max_recovery_ticks = max(max_recovery_ticks, ticks)
            for arm in ARMS[1:]:
                action_differences[arm] += int(f['actions'][arm] != f['actions']['full'])
            alt = f['responses'].get('full_alternative')
            if alt:
                alternate_available += 1
                alternate_different += int(alt['response'] != f['responses']['full']['response'])
                if f['turn'] == 19:
                    final_alternate_available += 1
                    final_alternate_different += int(alt['response'] != f['responses']['full']['response'])
        screened += int(frames[r]['screen']['eligible'])
        if frames[r]['screen']['eligible']:
            public_screen_indices.append(case_index)
        alt = frames[r]['responses'].get('full_alternative')
        divergent = bool(alt) and alt['response'] != frames[r]['responses']['full']['response']
        divergent_at_rupture += int(divergent)
        if divergent:
            divergent_indices.append(case_index)
        table = collections.Counter()
        recovery_turn, recovery_censored = latency(case, 'full', 'matched_predictions')
        for j in range(8):
            a = frames[r + j]
            shift = int(a['full_mesh_route_shift'])
            first_recovery_next = int(not recovery_censored and recovery_turn == j + 2)
            table[(shift, first_recovery_next)] += 1
        session_tables.append(table)
        pre = sum(f['full_mesh_route_shift'] for f in frames[r - 3:r]) / 3
        post = sum(f['full_mesh_route_shift'] for f in frames[r:r + 3]) / 3
        spike_diffs.append(post - pre)
        pre_surprise = sum(f['full_surprise'] for f in frames[r - 3:r]) / 3
        post_surprise = sum(f['full_surprise'] for f in frames[r:r + 3]) / 3
        surprise_diffs.append(post_surprise - pre_surprise)
    out['source'] = {'wrapper_decisions': decisions, 'high_resistance_decisions': resistance_high,
                     'wrapper_changed_jevon_top_choice': source_changed,
                     'paired_interventions_available': alternate_available,
                     'paired_interventions_different_response': alternate_different,
                     'final_pair_available': final_alternate_available,
                     'final_pair_different_response': final_alternate_different,
                     'full_encounters_admitted': total_admitted, 'full_encounters_offered': 20 * n,
                     'full_encounters_requiring_consolidation': recovery_encounters,
                     'full_consolidation_ticks': recovery_ticks, 'full_max_consolidation_ticks_per_encounter': max_recovery_ticks,
                     'active_action_differences_from_full': dict(action_differences)}
    out['mesh']['post_rupture_route_shift_vs_first_recovery_next_turn'] = cluster_mi(session_tables, 52001)
    out['mesh']['post3_minus_pre3_shift_rate'] = {'mean_difference': sum(spike_diffs) / n,
                                                   'paired_session_bootstrap_95_ci': boot_mean(spike_diffs, 52002)}
    out['mesh']['post3_minus_pre3_prediction_surprise'] = {'mean_difference': sum(surprise_diffs) / n,
                                                            'paired_session_bootstrap_95_ci': boot_mean(surprise_diffs, 52003)}
    def stratum(indices):
        if not indices:
            return {'n': 0}
        return {'n': len(indices),
                'full_restricted_mean_turns': sum(match_times['full'][i] for i in indices) / len(indices),
                'no_mesh_restricted_mean_turns': sum(match_times['no_mesh'][i] for i in indices) / len(indices)}
    out['screen'] = {'public_nontrivial_at_rupture': screened, 'actual_divergent_at_rupture': divergent_at_rupture,
                     'public_screen_stratum': stratum(public_screen_indices),
                     'actual_divergence_stratum_outcome_selected': stratum(divergent_indices),
                     'primary_analysis_includes_all_completed_sessions': True,
                     'note': 'Actual divergence is outcome-defined and descriptive; it was not used to select the primary sample.'}
    return out
