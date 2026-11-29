"""Read real acoustic information through Amelia 0.4 and Pandemonium.

This is a descriptive, source-anchored encounter with matched controls, not a
claim that a known whale recording can converse with Amelia or that a name is
an independently existing entity. See RUN_PROTOCOL.md before running.
"""
import argparse
import copy
import hashlib
import json
import math
import os
import random
import subprocess
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path[:0] = [str(REPO), str(HERE), str(HERE.parent / 'pandemonium')]
from receiver import EncounterProcess
import pandemonium
from subdecadence import canonical, digest, deal, card_attention

FS = 32000
BANDS = np.geomspace(100, 15900, 11)


def sha_file(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''): h.update(chunk)
    return h.hexdigest()


def audio_features(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-ac', '1', '-ar', str(FS),
                          '-f', 'f32le', 'pipe:1'], capture_output=True, check=True).stdout
    audio = np.frombuffer(raw, dtype='<f4').astype(np.float64)
    if len(audio) % FS or len(audio) < FS * 10:
        raise ValueError('expected at least ten complete one-second frames')
    freq = np.fft.rfftfreq(FS, 1 / FS)
    hann = np.hanning(FS)
    features = []
    for block in audio.reshape(-1, FS):
        rms = float(np.sqrt(np.mean(block * block)))
        spectrum = np.abs(np.fft.rfft((block - block.mean()) * hann)) ** 2
        energy = np.array([spectrum[(freq >= lo) & (freq < hi)].sum() for lo, hi in zip(BANDS[:-1], BANDS[1:])])
        energy = np.sqrt(energy)
        if not np.isfinite(energy).all() or energy.sum() <= 0: raise ValueError('silent or invalid acoustic frame')
        energy /= energy.sum()
        centroid = float(np.sum(freq * spectrum) / max(float(spectrum.sum()), 1e-30))
        features.append({'bands': [float(x) for x in energy], 'rms': rms, 'spectral_centroid_hz': centroid})
    return features


def source_order(features):
    x = np.asarray([v['bands'] for v in features])
    if np.max(np.abs(x - x[0])) < 1e-12: raise ValueError('VOID: encoded input is constant')
    statistic = lambda a: float(np.mean(np.linalg.norm(np.diff(a, axis=0), axis=1)))
    observed = statistic(x)
    rng = np.random.default_rng(20261129)
    null = [statistic(x[rng.permutation(len(x))]) for _ in range(999)]
    return {'statistic': 'mean consecutive Euclidean distance in 10-band input; smaller is smoother',
            'observed': observed, 'shuffled_mean': float(np.mean(null)),
            'shuffled_2_5_97_5_percentiles': [float(v) for v in np.quantile(null, [.025, .975])],
            'shuffles': len(null), 'empirical_one_sided_p': (1 + sum(v <= observed for v in null)) / (len(null)+1),
            'interpretation': 'descriptive source-order comparison; no user-unspecified threshold is imposed'}


def state(process):
    m = process.memory.read_memory_bias()
    return {'step_count': process.step_count, 'zone': process.current_zone,
            'memory_depth': len(process.memory.events), 'memory_bias': m.bias_vector,
            'memory_hysteresis': m.hysteresis_tension,
            'activation': [round(float(process.zones[i]['activation']), 8) for i in range(10)],
            'phase': [round(float(process.zones[i]['phaseAngle']), 8) for i in range(10)],
            'deformation': [round(float(x), 8) for x in process.deformation_tensor]}


def numogram_field(features):
    v = np.asarray(features['bands'], dtype=float)
    # The other pole of each pair is 9-z. Preserve the input's ten-band
    # distribution rather than reducing the whole event to one digital root.
    out = .8 * v + .2 * v[::-1]
    out /= out.sum()
    return [float(x) for x in out]


def make_offer(features, process, prefix, index, full):
    field = numogram_field(features)
    source = {'bands': [round(x, 8) for x in features['bands']], 'rms': round(features['rms'], 9),
              'spectral_centroid_hz': round(features['spectral_centroid_hz'], 4)}
    previous = state(process)
    source_digest = digest(source)
    material = {'source': source, 'prior_numogram_digest': digest(previous), 'mapping': 'AMELIA04_ACOUSTIC_SYZYGY_1'}
    reading = deal(material) if full else None
    if reading:
        card = card_attention(reading)
        entity = reading['terminal_entity']
        if entity:
            pole = [0.0] * 10
            for z in entity['zones']: pole[z] += .5
            attention = [.50 * field[i] + .30 * card[i] + .20 * pole[i] for i in range(10)]
        else:
            attention = [.60 * field[i] + .40 * card[i] for i in range(10)]
    else:
        attention = field
    if abs(sum(attention) - 1) > 1e-8: raise ValueError('attention not normalised')
    zone = int(np.argmax(np.asarray(field)))
    offer = {'eventId': '%s-%04d' % (prefix, index), 'sourceDigest': source_digest, 'attentionVector': attention}
    return zone, offer, reading, source, previous


def apply(process, zone, offer):
    initial = process.step(input_zone=zone, encounter=offer)
    transition = initial
    decisions = [x for x in transition['decisions'] if x['eventId'] == offer['eventId']]
    if len(decisions) != 1: raise ValueError('offered event did not receive a decision')
    recovery = []
    while not decisions[0]['applied']:
        if decisions[0]['disposition'] != 'DEFER' or len(recovery) >= 40:
            raise ValueError('event not admitted: ' + decisions[0]['disposition'])
        process.memory.consolidate_strain()
        transition = process.step(input_zone=zone, encounter=None)
        recovery.append({'from': transition['from_zone'], 'to': transition['to_zone'],
                         'gate': transition['selected_gate_id']})
        decisions = [x for x in transition['decisions'] if x['eventId'] == offer['eventId']]
        if len(decisions) != 1: raise ValueError('queued event lost')
    if transition['queue_length']: raise ValueError('queue not empty after admission')
    return {'from_zone': transition['from_zone'], 'to_zone': transition['to_zone'],
            'selected_gate_id': transition['selected_gate_id'], 'admitted': True,
            'recovery': recovery, 'initial_from': initial['from_zone'], 'initial_to': initial['to_zone'],
            'selected_scores': [{'target': x['target'], 'native': x['native'],
                                 'attention': x['attention'], 'score': x['score']}
                                for x in transition['gate_scores']]}


def path_name(frm, to):
    e = pandemonium.lemur(frm, to)
    return {'mesh': e['mesh'], 'name': e['name'], 'zones': e['zones']} if e else None


def direct_event(features, process, index, arm):
    zone, offer, _, _, _ = make_offer(features, process, arm, index, False)
    return apply(process, zone, offer)


def run(source_dir, out):
    manifest = json.loads((source_dir / 'SOURCE.json').read_text())
    path = source_dir / 'orcasound_excerpt.flac'
    if sha_file(path) != manifest['excerpt_sha256']: raise ValueError('source audio hash mismatch')
    if sha_file(source_dir / 'annotations.txt') != manifest['annotation_sha256']: raise ValueError('source annotation hash mismatch')
    pandemonium.validate()
    features = audio_features(path)
    order = source_order(features)  # performed before any source reaches Amelia
    (out / 'SOURCE_ORDER.json').write_text(json.dumps(order, indent=2, sort_keys=True)+'\n')
    (out / 'SOURCE.json').write_text(json.dumps(manifest, indent=2, sort_keys=True)+'\n')
    (out / 'source_features.json').write_text(json.dumps(features, indent=2)+'\n')
    rng = random.Random(20261129)
    indexes = list(range(len(features)))
    rng.shuffle(indexes)
    full, direct, shuffled = [EncounterProcess(current_zone=7) for _ in range(3)]
    events, direct_events, shuffled_events = [], [], []
    source_offset = int(manifest['excerpt_start_seconds'])
    with (out / 'encounters.jsonl').open('x', encoding='utf-8') as journal:
        for i, f in enumerate(features):
            zone, offer, reading, source, before = make_offer(f, full, 'full', i, True)
            local = copy.deepcopy(full)
            local_direct = direct_event(f, local, i, 'local-direct')
            applied = apply(full, zone, offer)
            after = state(full)
            trace = {'index': i, 'source_relative_second': source_offset+i, 'source': source,
                     'numogram_input_zone': zone, 'source_attention': numogram_field(f),
                     'offer_attention': offer['attentionVector'], 'before': before, 'reading': reading,
                     'transition': applied, 'after': after,
                     'passage_entity': path_name(applied['from_zone'], applied['to_zone']),
                     'same_state_without_subdecadence': local_direct,
                     'local_route_changed': applied['to_zone'] != local_direct['to_zone']}
            journal.write(canonical(trace)+'\n')
            journal.flush()
            os.fsync(journal.fileno())
            events.append(trace)
            direct_events.append(direct_event(f, direct, i, 'direct'))
            sf = features[indexes[i]]
            sz, so, sr, _, _ = make_offer(sf, shuffled, 'shuffled', i, True)
            st = apply(shuffled, sz, so)
            shuffled_events.append({'source_index': indexes[i], 'transition': st,
                                    'terminal_entity': sr['terminal_entity']['name'] if sr['terminal_entity'] else None})
    before_silent = {'full': state(full), 'direct': state(direct), 'shuffled': state(shuffled)}
    silent = {'full': [], 'direct': [], 'shuffled': []}
    for arm, process in (('full', full), ('direct', direct), ('shuffled', shuffled)):
        for _ in range(32):
            t = process.step(input_zone=None, encounter=None)
            silent[arm].append({'from_zone': t['from_zone'], 'to_zone': t['to_zone'], 'gate': t['selected_gate_id']})
    after_silent = {'full': state(full), 'direct': state(direct), 'shuffled': state(shuffled)}
    terminals = Counter(e['reading']['terminal_entity']['name'] for e in events if e['reading']['terminal_entity'])
    passages = Counter(e['passage_entity']['name'] for e in events if e['passage_entity'])
    terminal_by_name = {}
    for e in events:
        ent = e['reading']['terminal_entity']
        if ent:
            x = terminal_by_name.setdefault(ent['name'], {'mesh': ent['mesh'], 'zones': ent['zones'],
                                                          'count': 0, 'same_state_route_changes': 0})
            x['count'] += 1
            x['same_state_route_changes'] += int(e['local_route_changed'])
    first = [e['transition']['to_zone'] for e in events]
    direct_path = [e['to_zone'] for e in direct_events]
    shuffled_path = [e['transition']['to_zone'] for e in shuffled_events]
    result = {'source': manifest, 'scope': manifest['provenance'] + '; no two-way source contact',
              'numogram_core': 'Amelia 0.4 P3.16 process and research-port governed encounter adapter',
              'matrix_entries_validated': len(pandemonium.data()['entries']),
              'input_seconds': len(features), 'source_order': order,
              'admitted_events': sum(e['transition']['admitted'] for e in events),
              'governor_recovery_ticks': sum(len(e['transition']['recovery']) for e in events),
              'terminal_named_events': sum(terminals.values()), 'terminal_names': dict(terminals.most_common()),
              'terminal_by_name': terminal_by_name, 'passage_names': dict(passages.most_common()),
              'local_route_shifts_vs_direct_same_state': sum(e['local_route_changed'] for e in events),
              'different_zones_vs_continuing_direct': sum(a != b for a,b in zip(first, direct_path)),
              'different_zones_vs_shuffled_order': sum(a != b for a,b in zip(first, shuffled_path)),
              'source_regions': {'full': Counter('Warp' if x in (3,6) else 'Plex' if x in (0,9) else 'Time-Circuit' for x in first)},
              'before_silent': before_silent, 'after_silent': after_silent, 'silent_transitions': silent,
              'formal_code': 'not assigned',
              'formal_code_reason': 'The mirror/noise instrument validity Z and N/U/P/G checks were not completed; a passive source cannot pass C.',
              'interpretation_note': 'Names index a documented 45-pair symbolic matrix; they are not identity claims or translations of whale calls.'}
    (out / 'CONTROLS.json').write_text(json.dumps({'direct': direct_events, 'shuffled': shuffled_events,
                                                   'permutation': indexes}, indent=2)+'\n')
    (out / 'RESULTS.json').write_text(json.dumps(result, indent=2, sort_keys=True)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('source', 'before_silent', 'after_silent', 'silent_transitions')},indent=2,sort_keys=True),flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--source', required=True)
    p.add_argument('--out', required=True)
    a = p.parse_args()
    output = Path(a.out)
    output.mkdir(parents=True, exist_ok=False)
    run(Path(a.source), output)
