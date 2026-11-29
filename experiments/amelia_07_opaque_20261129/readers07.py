"""Matched cyclic readers and the Amelia 0.4 P3.16 research-port receiver.

The linguistic comparison is a trained 60-feature token-history model, not an
LLM. Every learned arm has identical classifier architecture and sample size.
"""
import hashlib
import math
import sys
from pathlib import Path

import numpy as np
from scipy.special import softmax

from opaque_source import ACTIONS, EMISSIONS, GOALS, EMISSION_ZONES

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / 'amelia_04_observable_probes_20261129'
OLD = HERE.parent / 'amelia_05_nonstationary_20261129'
sys.path[:0] = [str(PRIOR), str(OLD)]
from adaptive_mesh import EncounterProcess, SurpriseGain
from encoding import encode, mesh_span
from probe_policy import pick_action
from readers import num_vector

ARMS = ('dynamic', 'fixed', 'no_mesh', 'linguistic', 'history_transition', 'shuffled_map')
NUMOGRAM = ('dynamic', 'fixed', 'no_mesh', 'shuffled_map')
SHUFFLED_ZONES = dict(zip(EMISSIONS, (7, 1, 8, 3, 5)))


def pad(values, count):
    values = list(values)[-count:]
    return [0.0] * (count - len(values)) + values


def linguistic_vector(ctx):
    sequence = []
    for a, e in ctx['history'][-4:]:
        sequence += [float(a == x) for x in ACTIONS]
        sequence += [float(e == x) for x in EMISSIONS]
    sequence = pad(sequence, 44)
    n = max(1, len(ctx['history']))
    response_counts = [sum(e == x for _, e in ctx['history']) / n for x in EMISSIONS]
    action_counts = [sum(a == x for a, _ in ctx['history']) / n for x in ACTIONS]
    out = sequence + response_counts + action_counts + pad(ctx['surprise'], 4) + [len(ctx['history']) / 16]
    if len(out) != 60: raise ValueError('linguistic vector is not 60 dimensional')
    return out


def history_vector(ctx):
    h = ctx['history']
    n = max(1, len(h))
    joint = [sum(a == x and e == y for a, e in h) / n for x in ACTIONS for y in EMISSIONS]
    tail = []
    for a, e in h[-2:]:
        tail += [float(a == x) for x in ACTIONS] + [float(e == x) for x in EMISSIONS]
    response_counts = [sum(e == x for _, e in h) / n for x in EMISSIONS]
    out = joint + pad(tail, 22) + response_counts + [len(h) / 16] + pad(ctx['surprise'], 2)
    if len(out) != 60: raise ValueError('history vector is not 60 dimensional')
    return out


def new_context(kind, initial_zone=1):
    if kind not in ARMS: raise ValueError('unknown reader')
    return {'kind': kind, 'process': EncounterProcess(current_zone=initial_zone) if kind in NUMOGRAM else None,
            'gain': SurpriseGain() if kind in ('dynamic', 'shuffled_map') else None,
            'history': [], 'surprise': [], 'traces': []}


def representation(ctx):
    kind = ctx['kind']
    if kind in NUMOGRAM:
        return num_vector(ctx['process'], ctx['traces'], ctx['surprise'], kind != 'no_mesh')
    if kind == 'linguistic': return linguistic_vector(ctx)
    return history_vector(ctx)


def event_receive(ctx, action, response, prediction, case_id, turn):
    """Admit the response exactly once through the governed receiver."""
    p = float(prediction[response])
    if any(not math.isfinite(x) or x < 0 or x > 1 for x in prediction.values()) or abs(sum(prediction.values()) - 1) > 1e-7:
        raise ValueError('invalid prediction')
    surprise = min(1.0, -math.log(max(p, 1e-12)) / math.log(5))
    trace = None
    if ctx['kind'] in NUMOGRAM:
        process = ctx['process']
        kind = ctx['kind']
        gain_event = ctx['gain'].update(p) if ctx['gain'] is not None else {
            'probability_before_response': p, 'gain_after': 1 / 3 if kind == 'fixed' else 0.0}
        mix = gain_event['gain_after']
        zone_map = SHUFFLED_ZONES if kind == 'shuffled_map' else EMISSION_ZONES
        zone = zone_map[response]
        text = 'Intervention %s. Source response %s.' % (action, response)
        serial = encode(text)['mesh_serial']
        attention = [0.0] * 10
        attention[zone] += 1 - mix
        for z in mesh_span(serial): attention[z] += mix / 2
        event = {'eventId': '%s-%s-%s' % (case_id, kind, turn),
                 'sourceDigest': hashlib.sha256(text.encode()).hexdigest(), 'attentionVector': attention}
        transition = process.step(input_zone=zone, encounter=event)
        decisions = [x for x in transition['decisions'] if x['eventId'] == event['eventId']]
        if len(decisions) != 1: raise ValueError('missing offered event')
        retries = 0
        while not decisions[0]['applied']:
            if decisions[0]['disposition'] != 'DEFER' or retries >= 40:
                raise ValueError('event admission failed')
            process.memory.consolidate_strain()
            transition = process.step(input_zone=zone, encounter=None)
            decisions = [x for x in transition['decisions'] if x['eventId'] == event['eventId']]
            if len(decisions) != 1: raise ValueError('queued event lost')
            retries += 1
        if transition['queue_length']: raise ValueError('receiver queue not empty')
        trace = {'input_zone': zone, 'mesh_serial': serial, 'gain_event': gain_event,
                 'transition': transition, 'recovery_ticks': retries, 'admitted': True}
        ctx['traces'].append(trace)
    ctx['history'].append((action, response))
    ctx['surprise'].append(surprise)
    return trace


def response_features(vector, action, goal):
    v = np.asarray(vector, dtype=float)
    a = np.asarray([float(action == x) for x in ACTIONS])
    g = np.asarray([float(goal == x) for x in GOALS])
    return np.concatenate((v, a, g, np.outer(a, v).ravel(), np.outer(g, a).ravel()))


def predict_linear(features, model):
    x = (np.asarray(features, dtype=float) - np.asarray(model['mean'])) / np.asarray(model['scale'])
    return softmax(x @ np.asarray(model['coef']).T + np.asarray(model['intercept']), axis=-1)


def predict(ctx, action, model):
    v = representation(ctx)
    goal_p = predict_linear(v, model['goal'])
    features = np.asarray([response_features(v, action, goal) for goal in GOALS])
    conditional = predict_linear(features, model['response'])
    emission_p = goal_p @ conditional
    return ({g: float(goal_p[i]) for i, g in enumerate(GOALS)},
            {e: float(emission_p[i]) for i, e in enumerate(EMISSIONS)}, conditional)


def compile_models(models):
    return {arm: {kind: {key: np.asarray(value, dtype=float) for key, value in params.items()}
                  for kind, params in model.items()} for arm, model in models.items()}


def choose(ctx, model):
    ent = lambda x: -sum(float(v) * math.log(float(v)) for v in x if v > 0)
    scores = {}
    goal_probabilities = None
    for action in ACTIONS:
        goals, response, conditional = predict(ctx, action, model)
        weights = np.asarray([goals[g] for g in GOALS])
        goal_probabilities = weights
        scores[action] = max(0.0, ent(response.values()) - sum(weights[i] * ent(conditional[i]) for i in range(8)))
    tension = float(ctx['process'].governor.telemetry()['deformationFieldTension']) if ctx['process'] else 0.0
    mode = 'amelia' if ctx['process'] else ('linguistic' if ctx['kind'] == 'linguistic' else 'history')
    return pick_action(scores, {x for x in ACTIONS if x.startswith('PROBE_')},
                       list(map(float, goal_probabilities)), min(1.0, max(0.0, tension)), mode)
