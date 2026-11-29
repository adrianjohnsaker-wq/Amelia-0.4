"""Attach published annotations after reading; they never enter the receiver."""
import argparse
import json
from collections import Counter
from pathlib import Path


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--source', required=True)
    p.add_argument('--result', required=True)
    a = p.parse_args()
    intervals = []
    for line in (Path(a.source) / 'annotations.txt').read_text().splitlines():
        parts = line.split('\t')
        if len(parts) < 3: continue
        try: start, end = float(parts[0]), float(parts[1])
        except ValueError: continue
        label = parts[2].strip()
        if label.upper().startswith('S19') and '?' not in label:
            intervals.append((start, end, label))
    rows = [json.loads(s) for s in (Path(a.result) / 'encounters.jsonl').read_text().splitlines()]
    selected = []
    for e in rows:
        t = e['source_relative_second']
        matches = [label for start,end,label in intervals if start < t+1 and end > t]
        if matches:
            name = e['reading']['terminal_entity']
            selected.append({'source_second': t, 'published_annotations': matches,
                             'terminal_entity': name['name'] if name else None,
                             'terminal_mesh': name['mesh'] if name else None,
                             'actual_zone': e['transition']['to_zone'],
                             'same_state_route_changed': e['local_route_changed']})
    result = {'annotated_frames': len(selected), 'terminal_names': dict(Counter(
              x['terminal_entity'] for x in selected if x['terminal_entity'])),
              'matched_route_changes': sum(x['same_state_route_changed'] for x in selected), 'frames': selected,
              'scope': 'Author labels added only after the run; overlaps do not establish whale identity, translation or meaning.'}
    (Path(a.result)/'ANNOTATION_OVERLAP.json').write_text(json.dumps(result, indent=2, sort_keys=True)+'\n')
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
