"""Explicit, testable active selection with a shared probe cost."""
import math


def pick_action(expected_information, probe_actions, belief, zone_tension, mode,
                probe_cost=.12, tension_weight=.25):
    if not expected_information or mode not in ('amelia', 'history', 'linguistic'):
        raise ValueError('missing action scores or invalid policy')
    if not 0 <= zone_tension <= 1 or any(not 0 <= p <= 1 for p in belief):
        raise ValueError('invalid public beliefs or tension')
    if abs(sum(belief) - 1) > 1e-7 or len(belief) < 2:
        raise ValueError('belief must be normalised')
    entropy = -sum(p * math.log(p) for p in belief if p > 0) / math.log(len(belief))
    scores = {}
    for action, info in expected_information.items():
        score = float(info) - (probe_cost if action in probe_actions else 0.0)
        if mode == 'amelia' and action in probe_actions:
            score += tension_weight * zone_tension * entropy
        scores[action] = score
    selected = min(scores, key=lambda action: (-scores[action], action))
    return selected, {'scores': scores, 'belief_entropy_normalised': entropy,
                      'zone_tension': zone_tension, 'probe_cost': probe_cost,
                      'tension_weight': tension_weight if mode == 'amelia' else 0.0}
