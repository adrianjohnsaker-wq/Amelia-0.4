"""Separate responsive source: cyclic wrapper plus verified real Jevon drive.

The neural model is evaluated on all 72 goal/phase combinations at startup.
Subsequent conditional calls use its cache. Only source emissions are returned
to readers; counterfactual results and state are disclosed after the run.
"""
import hashlib
import json
import secrets
import sys
from pathlib import Path

from opaque_source import ACTIONS, EMISSIONS, GOALS, OpaqueCyclicSource, transition
from jevon_drive import (DIRECTIONS, EXPECTED_WEIGHTS, LAYOUT_SEED, NAMES,
                         JevonLikelihood, observable_board, canonical)

HERE = Path(__file__).resolve().parent


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def snapshot(state):
    return {'phase': state.phase, 'prev_phase': state.prev_phase,
            'tension_hundredths': state.tension, 'goal': state.active_goal,
            'turn': state.turn, 'emission_offset': state.emission_offset}


def make_backend():
    layout = observable_board(LAYOUT_SEED, 12)
    runner = JevonLikelihood()
    runner.reset(layout)
    points = layout['probe_layout']['checkpoints'][:9]
    table = [[None] * 9 for _ in GOALS]
    for phase, point in enumerate(points):
        ranked = runner.ranked(point)
        for i, goal in enumerate(NAMES):
            table[i][phase] = DIRECTIONS.index(ranked[goal][0])
    expected = json.loads((HERE / 'jevon_drive_table.json').read_text())
    if table != expected['drive_by_goal_and_phase'] or digest(table) != expected['table_sha256']:
        raise ValueError('live Jevon model choices do not match the pinned table')
    return runner, points, table


def send(value):
    print(canonical(value), flush=True)


def main():
    runner, points, table = make_backend()
    state = private = None
    frames, branches = [], {}
    send({'ok': True, 'ready': True, 'source_model_sha256': EXPECTED_WEIGHTS,
          'verified_goal_phase_choices': 72, 'neural_forward_batches': runner.calls,
          'drive_table_sha256': digest(table)})

    def advance(s, action):
        if action not in ACTIONS:
            raise ValueError('unknown intervention')
        goal = private['goal_before'] if s.turn < private['rupture_turn'] else private['goal_after']
        s.set_goal(goal)
        before = snapshot(s)
        phase, _, base, _ = transition(goal, s.phase, s.tension, action)
        ranked = runner.ranked(points[phase])
        jevon_choice = ranked[goal][0]
        drive = DIRECTIONS.index(jevon_choice)
        if drive != table[GOALS.index(goal)][phase]:
            raise ValueError('Jevon output changed after source initialisation')
        out = s.step(action)
        expected = EMISSIONS[(EMISSIONS.index(base) + drive + s.emission_offset) % 5]
        if out != expected:
            raise ValueError('source emission did not use the selected Jevon output')
        return {'action': action, 'emission': out, 'before': before,
                'after': snapshot(s), 'base_emission': base,
                'jevon_choice_internal': jevon_choice, 'jevon_drive': drive}

    for line in sys.stdin:
        try:
            req = json.loads(line)
            op = req['op']
            if op == 'init':
                if state is not None:
                    raise ValueError('previous case not complete')
                before = secrets.randbelow(8)
                alternatives = [i for i in range(8) if i != before]
                private = {'case_id': req['case_id'], 'source_seed': secrets.randbits(48),
                           'goal_before': GOALS[before],
                           'goal_after': GOALS[alternatives[secrets.randbelow(7)]],
                           'rupture_turn': 7 + secrets.randbelow(5),
                           'emission_offset': secrets.randbelow(2),
                           'salt': secrets.token_hex(32)}
                state = OpaqueCyclicSource(seed=private['source_seed'], active_goal=private['goal_before'],
                                           jevon_drive=table, emission_offset=private['emission_offset'])
                frames, branches = [], {}
                send({'ok': True, 'case_id': req['case_id'], 'commitment': digest(private)})
            elif op == 'step':
                if state is None or req['turn'] != state.turn or len(req.get('lock_sha256', '')) != 64:
                    raise ValueError('invalid case, turn or prediction lock')
                original = state.clone()
                alternatives = {a: advance(original.clone(), a) for a in ('PROBE_X', 'PROBE_Z')}
                actual = advance(state, req['action'])
                frames.append({'turn': req['turn'], 'lock_sha256': req['lock_sha256'],
                               'actual': actual, 'alternatives': alternatives})
                send({'ok': True, 'turn': req['turn'], 'lock_sha256': req['lock_sha256'],
                      'action': actual['action'], 'emission': actual['emission']})
            elif op == 'fork':
                if state is None or req['turn'] != state.turn:
                    raise ValueError('invalid fork time')
                key = str(req['turn'])
                if key in branches:
                    raise ValueError('fork already exists')
                names = req['arms']
                if len(set(names)) != len(names) or not names:
                    raise ValueError('invalid branch arms')
                branches[key] = {'origin': snapshot(state),
                                 'states': {name: state.clone() for name in names},
                                 'traces': {name: [] for name in names}}
                send({'ok': True, 'turn': state.turn,
                      'origin_commitment': digest({'origin': snapshot(state), 'salt': private['salt']})})
            elif op == 'branch_step':
                b = branches[str(req['fork_turn'])]
                arm = req['arm']
                if len(req.get('lock_sha256', '')) != 64:
                    raise ValueError('branch response requires a prior lock')
                frame = advance(b['states'][arm], req['action'])
                frame['lock_sha256'] = req['lock_sha256']
                b['traces'][arm].append(frame)
                send({'ok': True, 'action': frame['action'], 'emission': frame['emission']})
            elif op == 'reveal':
                if state is None or state.turn != 16:
                    raise ValueError('reveal requires all 16 main responses')
                send({'ok': True, 'private': private, 'frames': frames,
                      'branches': {k: {'origin': v['origin'], 'traces': v['traces']}
                                   for k, v in branches.items()}})
                state = private = None
                frames, branches = [], {}
            elif op == 'quit':
                send({'ok': True})
                return
            else:
                raise ValueError('unknown operation')
        except Exception as exc:
            send({'ok': False, 'error': type(exc).__name__ + ': ' + str(exc)})


if __name__ == '__main__':
    main()
