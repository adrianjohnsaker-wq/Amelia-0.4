"""Audit the saved source-to-deal-to-admitted-passage records."""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'pandemonium'))
import pandemonium


def audit(folder):
    pandemonium.validate()
    results = json.loads((folder / 'RESULTS.json').read_text())
    rows = [json.loads(s) for s in (folder / 'encounters.jsonl').read_text().splitlines()]
    if len(rows) != results['input_seconds'] or len(rows) < 10: raise ValueError('incomplete source-frame record')
    offset = int(results['source']['excerpt_start_seconds'])
    names, changed, recovery = Counter(), 0, 0
    previous = None
    for i, e in enumerate(rows):
        if e['index'] != i or e['source_relative_second'] != offset+i: raise ValueError('source frame order changed')
        if previous is not None and e['before'] != previous: raise ValueError('Amelia state did not continue')
        previous = e['after']
        if abs(sum(e['offer_attention'])-1.0)>1e-8 or min(e['offer_attention'])<0: raise ValueError('invalid offer')
        if not e['transition']['admitted']: raise ValueError('source event was not admitted')
        if e['local_route_changed'] != (e['transition']['to_zone'] != e['same_state_without_subdecadence']['to_zone']):
            raise ValueError('local route comparison inconsistent')
        changed += e['local_route_changed']
        recovery += len(e['transition']['recovery'])
        reading = e['reading']
        cumulative = 0
        seen = set()
        for a in reading['aeons']:
            for c in a['set1'] + a['set2']:
                if c['card_id'] in seen: raise ValueError('a card was dealt twice')
                seen.add(c['card_id'])
            for pair in a['pairs']:
                if pair['from_zone'] + pair['to_zone'] != 9: raise ValueError('pair does not sum to nine')
                if pair['score'] != abs(pair['from_zone']-pair['to_zone']): raise ValueError('pair score mismatch')
            score = sum(x['score'] for x in a['pairs']) - sum(x['value'] for x in a['unmatched_set1'])
            cumulative += score
            if score != a['score'] or cumulative != a['cumulative_score']: raise ValueError('Aeon score mismatch')
        if cumulative != reading['terminal_score']: raise ValueError('terminal score mismatch')
        if cumulative <= 0:
            entity = pandemonium.data()['by_serial'][abs(cumulative)]
            if reading['terminal_entity'] != entity: raise ValueError('terminal matrix identity mismatch')
            names[entity['name']] += 1
        elif reading['terminal_entity'] is not None: raise ValueError('positive total selected an entity')
    if (changed != results['local_route_shifts_vs_direct_same_state'] or recovery != results['governor_recovery_ticks'] or
        dict(names) != results['terminal_names']): raise ValueError('summary does not match events')
    return {'status': 'PASS', 'source_frames': len(rows), 'admitted_events': len(rows),
            'matrix_entries': len(pandemonium.data()['entries']), 'named_terminals': sum(names.values()),
            'same_state_route_differences': changed, 'recovery_ticks': recovery,
            'scope': 'structural audit, not proof of external agency or an I-code'}


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('folder')
    a = p.parse_args()
    print(json.dumps(audit(Path(a.folder)), indent=2, sort_keys=True))
