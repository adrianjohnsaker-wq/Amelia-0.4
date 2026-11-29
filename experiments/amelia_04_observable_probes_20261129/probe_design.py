"""Select public geometry-derived interrogation checkpoints, without a hidden goal.

An interrogation pulse relocates the source to a documented maze checkpoint;
Jevon then emits its own legal next move. These are engineered laboratory
interventions, not a claim about naturally occurring outside communication.
"""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
PREVIOUS = REPO / 'experiments/jevon_interface_20261129'
sys.path[:0] = [str(PREVIOUS / 'third_party/jevon')]
from envs import maze

ACTIONS = ('north','east','south','west')


def observable_board(seed, limit=12):
    """Public tree maze and eight separated branch-end candidates.

    Selection sees the map, not a hidden goal or source response. The source
    subsequently samples any different ordered pair of these eight candidates.
    """
    state = maze.generate_maze(21, 'tree', seed)
    free = [(r,c) for r in range(state.size) for c in range(state.size) if state.free((r,c))]
    ends = []
    starts = []
    center = state.size // 2
    for pos in free:
        s=state.clone();s.position=pos
        legal=s.legal_actions()
        if len(legal)==1:
            ends.append(pos)
        eligible=0
        for action in legal:
            child=s.clone();child.step(action)
            eligible += len(child.legal_actions()) >= 2
        if eligible >= 2:
            starts.append(pos)
    if len(ends)<8 or not starts:
        raise ValueError('public map has fewer than eight suitable branch ends')
    start=min(starts,key=lambda p:(abs(p[0]-center)+abs(p[1]-center),p))
    distances=maze.bfs_distances(state.size,state.walls,start)
    eligible_ends=[p for p in ends if 4 <= distances[p] < maze.UNREACHABLE]
    if len(eligible_ends)<8:
        raise ValueError('too few branch ends separated from the public start')
    goals=sorted(random.Random(seed ^ 0xBB67AE85).sample(eligible_ends,8))
    layout=checkpoints(state,goals,limit)
    if layout['geometrically_unseparated_goal_pairs']:
        raise ValueError('public geometry could not distinguish all candidates with safe probes')
    rows=[''.join('#' if (r,c) in state.walls else '.' for c in range(state.size)) for r in range(state.size)]
    return {'maze_seed':seed,'rows':rows,'start':list(start),
            'candidates':{'G%d'%i:list(g) for i,g in enumerate(goals)},
            'switch_groups':None,'probe_layout':layout}


def checkpoints(state, goals, limit=12):
    """Choose positions by pairwise geometric goal disambiguation alone.

    No hidden source goal, actual source response, or learned Jevon score is
    used. Each pulse lands at least two maze moves from every candidate goal.
    """
    distances = [maze.bfs_distances(state.size, state.walls, g) for g in goals]
    candidates = []
    for r in range(state.size):
        for c in range(state.size):
            pos = (r,c)
            if not state.free(pos) or any(d[pos] < 2 for d in distances):
                continue
            s = state.clone(); s.position = pos
            legal = s.legal_actions()
            if len(legal) < 2:
                continue
            def neighbour(a):
                dr,dc=maze.DIRECTIONS[a]
                return (r+dr,c+dc)
            signature = tuple(min(legal, key=lambda a: (d[neighbour(a)], a)) for d in distances)
            pairs = frozenset((i,j) for i in range(8) for j in range(i+1,8) if signature[i] != signature[j])
            if pairs:
                candidates.append((pos, signature, pairs))
    remaining = set((i,j) for i in range(8) for j in range(i+1,8))
    chosen, signatures = [], set()
    while candidates and len(chosen) < limit:
        # Prefer novel geometric signatures after each candidate pair is covered.
        candidates.sort(key=lambda x: (-len(x[2] & remaining), x[1] in signatures,
                                        -len(set(x[1])), x[0]))
        position, signature, pairs = candidates.pop(0)
        chosen.append(position)
        signatures.add(signature)
        remaining.difference_update(pairs)
    if not chosen:
        raise ValueError('no safe interrogation checkpoints')
    return {'checkpoints': [list(p) for p in chosen],
            'geometrically_unseparated_goal_pairs': [list(x) for x in sorted(remaining)],
            'selection_uses': 'public map and all candidate-goal coordinates; not the selected hidden goal'}


def entropy(probabilities):
    return -sum(float(p)*math.log(float(p)) for p in probabilities if p > 0)


def expected_information(prior, response_by_goal):
    before = entropy(prior)
    total = 0.0
    for response in set(response_by_goal):
        mass = sum(float(prior[i]) for i in range(8) if response_by_goal[i] == response)
        if mass:
            posterior = [float(prior[i])/mass if response_by_goal[i] == response else 0.0 for i in range(8)]
            total += mass * entropy(posterior)
    return before - total
