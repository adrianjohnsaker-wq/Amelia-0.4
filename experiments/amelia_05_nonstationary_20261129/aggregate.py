"""Combine only verified evaluation shards; all statistics resample whole sessions."""
import argparse
import collections
import hashlib
import json
from pathlib import Path

from analysis import analyse
from audit import audit


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_cases(folder):
    events = collections.defaultdict(lambda: {'frames': []})
    attempts = collections.Counter()
    incomplete = collections.Counter()
    for line in (folder / 'journal.jsonl').open():
        e = json.loads(line)
        kind, case_id, data = e['kind'], e['case_id'], e['data']
        if kind == 'attempt':
            attempts[data['phase']] += 1
        if kind == 'incomplete':
            incomplete[data['reason']] += 1
        if case_id is None:
            continue
        if kind == 'source_commitment':
            events[case_id].update(data)
        elif kind == 'processed':
            events[case_id]['frames'].append(data)
        elif kind == 'source_reveal':
            events[case_id]['reveal'] = data
        elif kind == 'completed':
            events[case_id]['complete'] = True
    cases = [case for case in events.values() if case.get('complete') and case.get('phase') == 'evaluation']
    return cases, attempts, incomplete


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--calibration', required=True)
    parser.add_argument('--shards', nargs='+', required=True)
    parser.add_argument('--out', required=True)
    parser.add_argument('--expected', type=int, default=80)
    parser.add_argument('--expected-calibration', type=int, default=48)
    args = parser.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    status_path = out / 'AGGREGATION_STATUS.json'
    status = {'status': 'incomplete', 'shards_checked': []}
    status_path.write_text(json.dumps(status, indent=2) + '\n')
    calibration = Path(args.calibration)
    model_hash = digest(calibration / 'fitted_readers.json')
    frozen = json.loads((calibration / 'fitted_readers.json').read_text())
    if frozen['calibration_complete'] != args.expected_calibration:
        raise ValueError('wrong calibration sample size')
    calibration_audit = audit(calibration)
    if calibration_audit['complete_worlds_checked'] != args.expected_calibration:
        raise ValueError('calibration journal has wrong completed-world count')
    cal_manifest = json.loads((calibration / 'manifest.json').read_text())
    cases, ids, seeds = [], set(), set()
    attempt_counts, incomplete = collections.Counter(), collections.Counter()
    for folder in map(Path, args.shards):
        checked = audit(folder)
        if digest(folder / 'fitted_readers.json') != model_hash:
            raise ValueError('shard calibration differs')
        manifest = json.loads((folder / 'manifest.json').read_text())
        if manifest != cal_manifest:
            raise ValueError('shard runtime or source manifest differs')
        shard, attempts, failures = load_cases(folder)
        if checked['complete_worlds_checked'] != len(shard):
            raise ValueError('shard contains non-evaluation complete worlds')
        for c in shard:
            if c['case_id'] in ids or c['maze_seed'] in seeds:
                raise ValueError('duplicate case or world seed')
            ids.add(c['case_id'])
            seeds.add(c['maze_seed'])
        cases.extend(shard)
        attempt_counts.update(attempts)
        incomplete.update(failures)
        status['shards_checked'].append({'name': folder.name, 'n': len(shard), **checked})
        status_path.write_text(json.dumps(status, indent=2, sort_keys=True) + '\n')
    if len(cases) != args.expected:
        raise ValueError('expected %d evaluation sessions, got %d' % (args.expected, len(cases)))
    result = analyse(cases)
    result.update({'status': 'complete', 'calibration_complete': frozen['calibration_complete'],
                   'evaluation_target': args.expected, 'attempted_by_phase': dict(attempt_counts),
                   'incomplete_reasons': dict(incomplete), 'fitted_sha256': model_hash,
                   'calibration_journal_head_sha256': calibration_audit['journal_head_sha256'],
                   'shard_journal_heads_sha256': {s['name']: s['journal_head_sha256'] for s in status['shards_checked']},
                   'scope': 'Amelia 0.4 P3.16 research port; known Jevon with engineered stateful wrapper; not tablet or unknown intelligence'})
    (out / 'RESULT.json').write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
    status.update({'status': 'PASS', 'evaluation_worlds': len(cases), 'calibration_audit': calibration_audit,
                   'fitted_sha256': model_hash, 'manifest_sha256': digest(calibration / 'manifest.json'),
                   'limitation': 'Journal order and consistency are locally checked, not independently timestamped.'})
    status_path.write_text(json.dumps(status, indent=2, sort_keys=True) + '\n')
    print(json.dumps(result, indent=2, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
