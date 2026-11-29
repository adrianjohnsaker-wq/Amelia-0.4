"""Known Jevon source with an explicitly engineered hidden regime and hysteresis."""
import copy
import hashlib
import json
import random
import secrets
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / 'jevon_interface_20261129'
sys.path[:0] = [str(PREVIOUS), str(PREVIOUS / 'third_party/jevon')]
from envs import maze
from jevon.inference import maze_state_sample
from jevon_adapter import load_runner
import torch

ARMS = ('full', 'no_mesh', 'linguistic', 'history_full', 'history_recent')


def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False)


def sha(x):
    return hashlib.sha256(canonical(x).encode()).hexdigest()


def send(x):
    print(canonical(x), flush=True)


def resistance_next(resistance, previous, action):
    return min(2, resistance + 1) if previous == action else max(0, resistance - 1)


def select_source_response(probabilities, resistance):
    ranking = sorted(probabilities, key=lambda k: (-probabilities[k], k))
    return ranking, ranking[1 if resistance >= 2 else 0]


def construct_board(seed):
    s = maze.generate_maze(21, 'tree', seed)
    cells = sorted((r, c) for r in range(s.size) for c in range(s.size) if s.free((r, c)))
    center = s.size // 2
    starts = sorted(cells, key=lambda p: (abs(p[0] - center) + abs(p[1] - center), p))
    for start in starts:
        trial = s.clone()
        trial.position = start
        eligible = []
        for action in trial.legal_actions():
            child = trial.clone()
            child.step(action)
            if len(child.legal_actions()) >= 2:
                eligible.append(action)
        if len(eligible) < 2:
            continue
        d = maze.bfs_distances(s.size, s.walls, start)
        far = [p for p in cells if 41 <= d[p] < maze.UNREACHABLE]
        if len(far) < 8:
            continue
        child = trial.clone()
        child.step(eligible[0])
        neighbours = {}
        for action in child.legal_actions():
            nxt = child.clone()
            nxt.step(action)
            neighbours[action] = maze.bfs_distances(s.size, s.walls, nxt.position)
        groups = {}
        for goal in far:
            best = min(neighbours, key=lambda action: (neighbours[action][goal], action))
            groups.setdefault(best, []).append(goal)
        groups = sorted((v for v in groups.values() if len(v) >= 4), key=len, reverse=True)
        if len(groups) >= 2:
            rng = random.Random(seed ^ 0x6A09E667)
            group_a, group_b = rng.sample(groups[0], 4), rng.sample(groups[1], 4)
            goals = sorted(group_a + group_b)
            membership = {"G%d" % i: (0 if goal in group_a else 1) for i, goal in enumerate(goals)}
            return s, start, goals, membership
    raise ValueError('no suitable public board')


def main():
    runner = load_runner(PREVIOUS / 'third_party/jevon/runs/jevon-final')
    source = private = goal_positions = None
    turn = 0
    send({'ok': True, 'ready': True})
    for line in sys.stdin:
        try:
            req = json.loads(line)
            op = req['op']
            if op == 'init':
                seed, case_id, names = int(req['maze_seed']), req['case_id'], req['arms']
                if not names or any(name not in ARMS for name in names) or len(set(names)) != len(names):
                    raise ValueError('invalid arm set')
                template, start, goals, membership = construct_board(seed)
                before = secrets.randbelow(8)
                opposite = [i for i in range(8) if membership['G%d' % i] != membership['G%d' % before]]
                after = opposite[secrets.randbelow(len(opposite))]
                private = {'case_id': case_id, 'goal_before': before, 'goal_after': after,
                           'rupture_turn': 7 + secrets.randbelow(5), 'salt': secrets.token_hex(32)}
                goal_positions = goals
                source = {}
                for name in names:
                    s = template.clone()
                    s.position, s.goal, s.visited = start, goals[before], {start}
                    source[name] = {'state': s, 'resistance': 0, 'previous_action': None, 'private_trace': []}
                turn = 0
                runner.reset_cache()
                rows = [''.join('#' if (r, c) in template.walls else '.' for c in range(template.size))
                        for r in range(template.size)]
                send({'ok': True, 'case_id': case_id, 'commitment': sha(private), 'rows': rows,
                      'start': list(start), 'candidates': {'G%d' % i: list(g) for i, g in enumerate(goals)},
                      'switch_groups': membership})
            elif op == 'step':
                if (source is None or int(req['turn']) != turn or not isinstance(req.get('lock_sha256'), str)
                        or len(req['lock_sha256']) != 64 or any(c not in '0123456789abcdef' for c in req['lock_sha256'])):
                    raise ValueError('missing source, incorrect turn, or missing prediction lock')
                actions = req['actions']
                if set(actions) != set(source):
                    raise ValueError('one action for every active branch is required')
                target_index = private['goal_before'] if turn < private['rupture_turn'] else private['goal_after']
                work = []
                for name, action in actions.items():
                    arm = source[name]
                    arm['state'].goal = goal_positions[target_index]
                    work.append((name, arm, action, False))
                if req.get('alternative') is not None:
                    if req['alternative'] == actions['full']:
                        raise ValueError('alternative intervention must differ')
                    shadow = copy.deepcopy(source['full'])
                    work.append(('full_alternative', shadow, req['alternative'], True))
                samples, pending, output = [], [], {}
                for label, arm, action, is_alt in work:
                    state = arm['state']
                    previous = list(state.position)
                    if state.solved() or action not in state.legal_actions():
                        raise ValueError('terminal state or illegal intervention')
                    state.step(action)
                    if state.solved() or len(state.legal_actions()) < 2:
                        raise ValueError('terminal or no-model-choice state')
                    arm['resistance'] = resistance_next(arm['resistance'], arm['previous_action'], action)
                    arm['previous_action'] = action
                    sample = maze_state_sample(state, uid=label)
                    sample.questions = [q for q in sample.questions if q.name == 'action']
                    if len(sample.questions) != 1:
                        raise ValueError('no unique model choice')
                    sample.questions[0].probs = [0.0] * len(sample.questions[0].probs)
                    samples.append(sample)
                    pending.append((label, arm, action, previous, list(state.position), state.legal_actions(), is_alt))
                with torch.inference_mode():
                    answers = runner.answer(samples)
                by_uid = {x['uid']: x for x in answers}
                for label, arm, action, previous, after_push, legal, is_alt in pending:
                    ans = by_uid[label]
                    ranking, response = select_source_response(ans['probabilities'], arm['resistance'])
                    # The wrapper's memory, not Jevon's own hidden state, selects
                    # second choice after repeated interventions raise resistance.
                    if response not in legal or not arm['state'].step(response):
                        raise ValueError('source produced illegal response')
                    public = {'intervention': action, 'response': response, 'before': previous,
                              'after_intervention': after_push, 'after': list(arm['state'].position),
                              'legal_actions': legal, 'status': 'model_choice_with_hysteretic_wrapper'}
                    output[label] = public
                    arm['private_trace'].append({'turn': turn, 'resistance': arm['resistance'],
                        'model_top': ranking[0], 'wrapper_choice': response, 'model_probabilities': ans['probabilities']})
                turn += 1
                send({'ok': True, 'turn': turn - 1, 'lock_sha256': req['lock_sha256'], 'responses': output})
            elif op == 'reveal':
                if source is None or turn != 20:
                    raise ValueError('reveal requires all 20 turns')
                send({'ok': True, 'private': private,
                      'wrapper_trace': {name: arm['private_trace'] for name, arm in source.items()}})
                source, private, goal_positions, turn = None, None, None, 0
            elif op == 'abandon':
                source, private, goal_positions, turn = None, None, None, 0
                send({'ok': True})
            elif op == 'quit':
                send({'ok': True})
                return
            else:
                raise ValueError('unknown operation')
        except Exception as exc:
            send({'ok': False, 'error': type(exc).__name__ + ': ' + str(exc)})


if __name__ == '__main__':
    main()
