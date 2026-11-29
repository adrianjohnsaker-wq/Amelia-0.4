"""Experimental surprise-gated AQ/Mesh receiver and matched ablations.

This adapts the Amelia 0.4 P3.16 research port; it is not the deployed tablet.
The only error signal is the probability assigned to the observed source
response by a prediction made before that response arrived.
"""
import hashlib
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / 'jevon_interface_20261129'
ROOT = HERE.parents[1]
sys.path[:0] = [str(PREVIOUS), str(ROOT)]
from encoding import encode, mesh_span
from adapter import EncounterProcess


class SurpriseGain:
    def __init__(self, value=1/3, minimum=.05, maximum=.65, memory=.60):
        if not 0 <= minimum < value < maximum <= 1 or not 0 <= memory < 1:
            raise ValueError('invalid bounded Mesh gain parameters')
        self.value, self.minimum, self.maximum, self.memory = value, minimum, maximum, memory

    def update(self, predicted_probability):
        if not math.isfinite(predicted_probability) or not 0 <= predicted_probability <= 1:
            raise ValueError('invalid pre-response probability')
        surprise = min(1.0, -math.log(max(predicted_probability, 1e-12)) / math.log(4.0))
        target = self.minimum + (self.maximum - self.minimum) * surprise
        before = self.value
        self.value = self.memory * before + (1 - self.memory) * target
        return {'probability_before_response': predicted_probability, 'surprise': surprise,
                'gain_before': before, 'target': target, 'gain_after': self.value}


def attention_for(text, mesh_fraction):
    if not 0 <= mesh_fraction <= 1:
        raise ValueError('Mesh fraction outside 0..1')
    e = encode(text)
    mesh = [0.0] * 10
    for zone in mesh_span(e['mesh_serial']):
        mesh[zone] += .5
    result = [(1 - mesh_fraction) * a + mesh_fraction * m for a, m in zip(e['arms']['aq'], mesh)]
    if min(result) < 0 or abs(sum(result) - 1) > 1e-12:
        raise ValueError('invalid attention mixture')
    return e, result


def receive(process, action, response, response_distribution_before, case_id, turn, mode, adaptive=None):
    """Admit the offered event; preserve all governed recovery ticks.

    ``dynamic`` updates only the Mesh fraction using the locked pre-response
    probability of the actually observed response. ``fixed`` retains the prior
    1/3 Mesh fraction; ``no_mesh`` removes it. All arms receive the same AQ zone.
    """
    if mode not in ('dynamic', 'fixed', 'no_mesh'):
        raise ValueError('invalid receiver mode')
    p = float(response_distribution_before[response])
    if (any(not math.isfinite(v) or not 0 <= v <= 1 for v in response_distribution_before.values()) or
            abs(sum(response_distribution_before.values()) - 1) > 1e-7):
        raise ValueError('response forecast must be normalised')
    if mode == 'dynamic':
        if adaptive is None:
            raise ValueError('dynamic gain state required')
        gain_event = adaptive.update(p)
        mix = gain_event['gain_after']
    else:
        mix = 1/3 if mode == 'fixed' else 0.0
        gain_event = {'probability_before_response': p, 'gain_after': mix}
    text = 'Intervention %s. Source response %s.' % (action, response)
    encoded, attention = attention_for(text, mix)
    event = {'eventId': '%s-%s-%02d' % (case_id, mode, turn),
             'sourceDigest': hashlib.sha256(text.encode()).hexdigest(), 'attentionVector': attention}
    transition = process.step(input_zone=encoded['aq']['zone'], encounter=event)
    initial = transition
    decisions = [d for d in transition['decisions'] if d['eventId'] == event['eventId']]
    if len(decisions) != 1:
        raise ValueError('offered encounter missing')
    recovery = []
    while not decisions[0]['applied']:
        if decisions[0]['disposition'] != 'DEFER' or len(recovery) >= 40:
            raise ValueError('event not admitted after bounded governed recovery')
        before = process.memory.hysteresis_tension
        process.memory.consolidate_strain()
        consolidated = process.memory.hysteresis_tension
        transition = process.step(input_zone=encoded['aq']['zone'], encounter=None)
        recovery.append({'memory_tension_before': before, 'memory_tension_after_consolidation': consolidated,
                         'transition': transition})
        decisions = [d for d in transition['decisions'] if d['eventId'] == event['eventId']]
        if len(decisions) != 1:
            raise ValueError('recovery lost queued encounter')
    if transition['queue_length']:
        raise ValueError('queue not empty after encounter')
    return {'event_id': event['eventId'], 'text': text, 'input_zone': encoded['aq']['zone'],
            'mesh_serial': encoded['mesh_serial'], 'gain_event': gain_event,
            'admitted': bool(decisions[0]['applied']), 'transition': transition,
            'initial_transition': initial if recovery else None, 'recovery': recovery}
