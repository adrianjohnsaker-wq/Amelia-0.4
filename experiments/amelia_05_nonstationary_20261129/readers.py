"""Shared adaptive baselines and matched reader representations."""
import math
import sys
from pathlib import Path
import numpy as np
from scipy.special import expit

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / 'jevon_interface_20261129'
ROOT = HERE.parents[1]
for path in (str(PREVIOUS), str(ROOT)):
    if path not in sys.path:
        sys.path.append(path)
from maze_readout import MazeModel
from encoding import encode

ACTIONS = ('north', 'east', 'south', 'west')
NAMES = tuple('G%d' % i for i in range(8))


def likelihood(model, position_after_intervention, goal, beta, noise):
    base = model.action_probabilities(position_after_intervention, goal, beta)
    n = len(base)
    return {a: (1 - noise) * base[a] + noise / n for a in base}


class ChangePointReader:
    """Exact filtering over the public family of one goal switch at turns 7–11.

    The response model is a calibrated noisy geometric likelihood; the
    hysteretic source rule itself remains hidden to every reader.
    """
    def __init__(self, switch_groups=None):
        self.weights = np.ones((5, 8, 8), dtype=float)
        for i in range(8):
            for j in range(8):
                if i == j or (switch_groups is not None and switch_groups[NAMES[i]] == switch_groups[NAMES[j]]):
                    self.weights[:, i, j] = 0.0
        self.weights /= self.weights.sum()

    def prior(self, turn):
        p = np.zeros(8)
        for ridx, rupture in enumerate(range(7, 12)):
            w = self.weights[ridx]
            p += w.sum(axis=1 if turn < rupture else 0)
        return p / p.sum()

    def update(self, turn, likelihoods):
        p = np.maximum(np.asarray(likelihoods, dtype=float), 1e-12)
        for ridx, rupture in enumerate(range(7, 12)):
            self.weights[ridx] *= p[:, None] if turn < rupture else p[None, :]
        total = self.weights.sum()
        if total <= 0 or not math.isfinite(total):
            raise ValueError('invalid adaptive belief')
        self.weights /= total


def recent_prior(model, history, beta, noise, width=5):
    p = np.ones(8) / 8
    for item in history[-width:]:
        for i, goal in enumerate(NAMES):
            p[i] *= likelihood(model, tuple(item['after_intervention']), goal, beta, noise)[item['response']]
        p /= p.sum()
    return p


def distributions(model, position, action, goal_p, beta, noise):
    after = model.move(position, action)
    result = {a: 0.0 for a in ACTIONS}
    for i, goal in enumerate(NAMES):
        if after == model.candidates[goal]:
            raise ValueError('predeclared goal-distance guard was violated')
        for a, v in likelihood(model, after, goal, beta, noise).items():
            result[a] += float(goal_p[i]) * v
    return result


def eligible_actions(model, position):
    return [a for a in model.legal_actions(position)
            if len(model.legal_actions(model.move(position, a))) >= 2]


def information_gain(model, position, action, goal_p, beta, noise):
    after = model.move(position, action)
    likelihoods = [likelihood(model, after, goal, beta, noise) for goal in NAMES]
    prior = np.asarray(goal_p, dtype=float)
    H = lambda p: -sum(float(x) * math.log(float(x)) for x in p if x > 0)
    before = H(prior)
    expected = 0.0
    for response in model.legal_actions(after):
        joint = prior * np.asarray([x[response] for x in likelihoods])
        mass = float(joint.sum())
        if mass > 0:
            expected += mass * H(joint / mass)
    return before - expected


def select_actions(model, position, p, beta, noise):
    choices = eligible_actions(model, position)
    if not choices:
        raise ValueError('no eligible intervention')
    scores = {a: information_gain(model, position, a, p, beta, noise) for a in choices}
    order = sorted(choices, key=lambda a: (-scores[a], a))
    return order[0], (order[1] if len(order) > 1 else None), scores


def _pad(values, length, pad=0.0):
    values = list(values)[-length:]
    return [pad] * (length - len(values)) + values


def num_vector(process, traces, surprise, include_mesh):
    hot = [float(i == process.current_zone) for i in range(10)]
    deform = list(process.deformation_tensor)
    bias = list(process.memory.read_memory_bias().bias_vector)
    visits = [v / 21.0 for v in process.zone_visit_counts]
    origins = _pad([x['transition']['from_zone'] / 9.0 for x in traces], 5)
    destinations = _pad([x['transition']['to_zone'] / 9.0 for x in traces], 5)
    meshes = _pad([x['mesh_serial'] / 44.0 for x in traces] if include_mesh else [], 5)
    errors = _pad(surprise, 5)
    vector = hot + deform + bias + visits + origins + destinations + meshes + errors
    if len(vector) != 60:
        raise ValueError('invalid Numogram representation')
    return vector


def linguistic_vector(history, start, position, surprise):
    words = []
    for h in history[-5:]:
        words += [float(h['intervention'] == a) for a in ACTIONS]
        words += [float(h['response'] == a) for a in ACTIONS]
    words = [0.0] * (40 - len(words)) + words
    att = [0.0] * 10
    for h in history:
        text = 'Intervention %s. Source response %s.' % (h['intervention'], h['response'])
        v = encode(text)['linguistic']['attention']
        att = [a + b for a, b in zip(att, v)]
    att = [x / max(1, len(history)) for x in att]
    displacement = [(position[0] - start[0]) / 21.0, (position[1] - start[1]) / 21.0]
    counts = [sum(h['response'] == a for h in history) / 20.0 for a in ACTIONS]
    vector = words + att + displacement + counts + [len(history) / 20.0] + _pad(surprise, 3)
    if len(vector) != 60:
        raise ValueError('invalid linguistic representation')
    return vector


def goal_features(model, position, prior, vector, goal_index):
    goal = NAMES[goal_index]
    r, c = model.candidates[goal]
    dr, dc = (r - position[0]) / 21.0, (c - position[1]) / 21.0
    distance = model.distances[goal][tuple(position)] / 441.0
    common = [math.log(max(float(prior[goal_index]), 1e-12)), dr, dc, distance]
    return common + list(vector) + [x * dr for x in vector] + [x * dc for x in vector]


def model_goals(model, position, prior, vector, params):
    x = np.asarray([goal_features(model, position, prior, vector, i) for i in range(8)])
    x = (x - np.asarray(params['mean'])) / np.asarray(params['scale'])
    p = expit(x @ np.asarray(params['coef']) + params['intercept']) + 1e-12
    return p / p.sum()


def argmax(p):
    return int(np.argmax(np.asarray(p)))
