"""Check local journal, source commitments, ordering and intervention decisions."""
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path


def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False)


def sha(x):
    return hashlib.sha256(canonical(x).encode()).hexdigest()


def audit(folder):
    folder = Path(folder)
    previous = '0' * 64
    per_case = defaultdict(list)
    counts = Counter()
    freeze = None
    for seq, line in enumerate((folder / 'journal.jsonl').read_text().splitlines(), 1):
        e = json.loads(line)
        claimed = e.pop('hash')
        if e['seq'] != seq or e['previous'] != previous or sha(e) != claimed:
            raise ValueError('journal digest or sequence mismatch')
        previous = claimed
        counts[e['kind']] += 1
        if e['kind'] == 'run_manifest':
            if hashlib.sha256((folder / 'manifest.json').read_bytes()).hexdigest() != e['data']['sha256']:
                raise ValueError('manifest mismatch')
        if e['kind'] == 'readers_frozen':
            if freeze is not None or hashlib.sha256((folder / 'fitted_readers.json').read_bytes()).hexdigest() != e['data']['sha256']:
                raise ValueError('reader freeze mismatch')
            freeze = seq
        if e['case_id'] is not None:
            per_case[e['case_id']].append(e)
    checked, forecasts, route_checks = 0, 0, 0
    for case_id, events in per_case.items():
        if not any(e['kind'] == 'completed' for e in events):
            continue
        expected = ['attempt', 'source_commitment', 'matched_initial_state'] + [
            kind for _ in range(20) for kind in ('forecast_lock', 'request_intent', 'source_responses', 'processed')
        ] + ['source_reveal', 'completed']
        if [e['kind'] for e in events] != expected:
            raise ValueError('wrong event sequence: ' + case_id)
        if case_id.startswith('evaluation-') and (freeze is None or events[0]['seq'] <= freeze):
            raise ValueError('evaluation before reader freeze')
        public = events[1]['data']
        initial = events[2]['data']
        if initial['full_sha256'] != initial['no_mesh_sha256']:
            raise ValueError('unmatched initial states')
        reveal = events[-2]['data']
        private = reveal['private']
        if sha(private) != public['commitment'] or private['case_id'] != case_id:
            raise ValueError('source commitment mismatch')
        if not 7 <= private['rupture_turn'] <= 11:
            raise ValueError('invalid rupture time')
        if public['switch_groups']['G%d' % private['goal_before']] == public['switch_groups']['G%d' % private['goal_after']]:
            raise ValueError('source did not switch public candidate groups')
        history = []
        for t in range(20):
            lock, intent, response, processed = [e['data'] for e in events[3 + 4 * t:7 + 4 * t]]
            payload = lock['payload']
            if payload['turn'] != t or sha(payload) != lock['sha256'] or intent['lock_sha256'] != lock['sha256'] or response['lock_sha256'] != lock['sha256']:
                raise ValueError('prediction lock mismatch')
            if payload['full_history_sha256'] != sha(history):
                raise ValueError('history hash mismatch')
            if any('"%s"' % secret in canonical(payload) for secret in ('goal_before', 'goal_after', 'rupture_turn', 'resistance', 'model_probabilities')):
                raise ValueError('private source field in prediction input')
            if processed['responses'] != response['responses'] or processed['lock_sha256'] != lock['sha256']:
                raise ValueError('source response mismatch')
            for arm, action in payload['actions'].items():
                info = payload['action_information_gain'][arm]
                expected_action = sorted(info, key=lambda x: (-info[x], x))[0]
                if action != expected_action or response['responses'][arm]['intervention'] != action:
                    raise ValueError('intervention does not match information-gain policy')
            for forecast in payload['matched_predictions'].values():
                for key in ('goal_probabilities', 'response_probabilities'):
                    if abs(sum(forecast[key].values()) - 1) > 1e-7:
                        raise ValueError('invalid prediction distribution')
            active = processed['full_transition']['transition']['to_zone']
            ablated = processed['local_no_mesh']['transition']['to_zone']
            for name in ('full_transition', 'local_no_mesh', 'yoked_no_mesh'):
                receiver = processed[name]
                if not receiver['admitted'] or receiver['transition']['queue_length'] != 0:
                    raise ValueError('source encounter was not fully admitted: ' + name)
                decisions = [d for d in receiver['transition']['decisions'] if d['eventId'] == receiver['event_id']]
                if len(decisions) != 1 or not decisions[0]['applied']:
                    raise ValueError('source encounter admission is not recorded')
                recovery = receiver['recovery']
                if recovery:
                    if receiver['initial_transition'] is None or recovery[-1]['transition'] != receiver['transition']:
                        raise ValueError('governed recovery record is incomplete')
                    for tick in recovery:
                        expected_tension = max(.02, round(tick['memory_tension_before'] * .82, 8))
                        if abs(expected_tension - tick['memory_tension_after_consolidation']) > 1e-8:
                            raise ValueError('recovery does not match native strain consolidation')
                elif receiver['initial_transition'] is not None:
                    raise ValueError('unexpected initial transition')
            full = processed['full_transition']
            local = processed['local_no_mesh']
            if len(full['recovery']) != len(local['recovery']):
                raise ValueError('local Mesh contrast has unmatched recovery length')
            if full['recovery']:
                before_full = [full['initial_transition']] + [x['transition'] for x in full['recovery'][:-1]]
                before_local = [local['initial_transition']] + [x['transition'] for x in local['recovery'][:-1]]
                if [(x['from_zone'], x['to_zone']) for x in before_full] != [(x['from_zone'], x['to_zone']) for x in before_local]:
                    raise ValueError('local Mesh contrast diverged before admission')
            if (active != ablated) != processed['full_mesh_route_shift']:
                raise ValueError('Mesh route comparison mismatch')
            history.append(response['responses']['full'])
            forecasts += 1
            route_checks += 1
        checked += 1
    return {'status': 'PASS', 'complete_worlds_checked': checked, 'forecast_turns_checked': forecasts,
            'local_route_comparisons_checked': route_checks, 'incomplete_attempts': counts['incomplete'],
            'events': sum(counts.values()), 'journal_head_sha256': previous,
            'limitation': 'Local consistency and order; not an external timestamp, independent source, or replication.'}


if __name__ == '__main__':
    print(json.dumps(audit(sys.argv[1]), indent=2, sort_keys=True))
