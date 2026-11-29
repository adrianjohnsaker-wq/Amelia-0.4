"""Descriptive checks on audited source traces, after the frozen evaluation."""
import argparse
import glob
import json
from pathlib import Path


def main():
    p = argparse.ArgumentParser()
    p.add_argument('root')
    p.add_argument('--out', required=True)
    args = p.parse_args()
    all_cases = {}
    for file in sorted(glob.glob(str(Path(args.root) / 'opaque-eval-[0-3]' / 'journal.jsonl'))):
        with open(file) as stream:
            for line in stream:
                row = json.loads(line)
                case = row['case_id']
                if case is None: continue
                c = all_cases.setdefault(case, {})
                if row['kind'] == 'source_reveal': c['source'] = row['data']
                elif row['kind'] == 'scored': c['scored'] = row['data']
    results = {'sessions': len(all_cases), 'main_turns': 0, 'main_jevon_effect': 0,
               'matched_probe_xy_different': 0, 'matched_alt_different_from_taken': 0,
               'active_first_action_different_vs_dynamic': {}, 'active_first_response_different_when_action_differs': {}}
    comparators = ('fixed', 'no_mesh', 'linguistic', 'history_transition', 'shuffled_map')
    for key in ('active_first_action_different_vs_dynamic', 'active_first_response_different_when_action_differs'):
        results[key] = {a: 0 for a in comparators}
    for c in all_cases.values():
        source, scored = c['source'], c['scored']
        frames = source['frames']
        for f in frames:
            results['main_turns'] += 1
            results['main_jevon_effect'] += f['actual']['jevon_drive'] != 0
        target = frames[scored['matched_turn']]
        results['matched_probe_xy_different'] += target['alternatives']['PROBE_X']['emission'] != target['alternatives']['PROBE_Z']['emission']
        results['matched_alt_different_from_taken'] += target['alternatives'][scored['matched_probe']]['emission'] != target['actual']['emission']
        branches = source['branches'][str(scored['active_fork_turn'])]['traces']
        a0 = branches['dynamic'][0]
        for arm in comparators:
            b0 = branches[arm][0]
            different = a0['action'] != b0['action']
            results['active_first_action_different_vs_dynamic'][arm] += different
            results['active_first_response_different_when_action_differs'][arm] += different and a0['emission'] != b0['emission']
    Path(args.out).write_text(json.dumps(results, indent=2, sort_keys=True) + '\n')
    print(json.dumps(results, indent=2, sort_keys=True))


if __name__ == '__main__': main()
