"""GOAL-RESPONSE-3: the learned partner model and its filter (design: R3_PROPOSAL.md; registration: REGISTRATION.md). Python 3.8 compatible.

The partner is a Cybergothic population, of which the interface has no model. Its readers therefore LEARN the partner's next-zone distribution from labelled training
episodes: P(x | last zone, cue zone, policy), by counts with back-off (last zone and cue; cue; policy; uniform), each level a Dirichlet prior on the one below (strength alpha).
The indifferent policy ignores the cue, so its rows depend on the last zone only. Imports the sealed GOAL-RESPONSE-2 library unchanged."""
import collections
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GR2 = os.path.abspath(os.path.join(HERE, "..", "goal_response_20261128"))
if GR2 not in sys.path:
    sys.path.insert(0, GR2)
import grlib as G  # noqa: E402  (the sealed GOAL-RESPONSE-2 library)

ENGINE = os.path.abspath(os.path.join(HERE, "..", "cybergothic", "engine_r7"))
POLICIES = G.STANCES                 # attend, complement, avoid, indifferent: the cue policy is ours; what the population does with it is its own ecology
VOLUMES = (0, 10, 25, 50, 100, 200)  # labelled training episodes per policy
HEADLINE = 200
WARM = 30.0                          # model time before the first cue
PULSE = 1.0                          # nutrient pulse (or depletion) on the rich channel of the named zone
INIT_ZONE = 0                        # the 'last zone' before the first answer, as the source sets it
IND = 3
MIX_HAZARD = 0.75                    # a stance hazard of 3/4 resets the policy belief to uniform at every step: the policy-blind reader (it knows the cue and the average response to it, not this partner's policy)


class Model(object):
    """Counts for the learned partner, with back-off. counts: n1[s][x], n2[s][y][x], n3[s][(xp, y)][x] (for the indifferent policy n3[s][(xp,)][x])."""

    def __init__(self, alpha):
        self.alpha = float(alpha)
        self.n1 = [collections.Counter() for _ in POLICIES]
        self.n2 = [collections.defaultdict(collections.Counter) for _ in POLICIES]
        self.n3 = [collections.defaultdict(collections.Counter) for _ in POLICIES]
        self._rows = {}

    def add(self, s, xs, ys):
        for t in range(len(xs)):
            xp = INIT_ZONE if t == 0 else xs[t - 1]
            x, y = xs[t], ys[t]
            self.n1[s][x] += 1
            if s != IND:
                self.n2[s][y][x] += 1
                self.n3[s][(xp, y)][x] += 1
            else:
                self.n3[s][(xp,)][x] += 1

    def _level(self, counter, prior):
        n = sum(counter.values())
        return [(counter[z] + self.alpha * prior[z]) / (n + self.alpha) for z in range(G.ZONES)]

    def row(self, s, xp, y):
        key = (s, xp, y if s != IND else None)
        if key not in self._rows:
            p = self._level(self.n1[s], [1.0 / G.ZONES] * G.ZONES)
            if s != IND:
                p = self._level(self.n2[s][y], p)
                p = self._level(self.n3[s][(xp, y)], p)
            else:
                p = self._level(self.n3[s][(xp,)], p)
            self._rows[key] = p
        return self._rows[key]

    def to_json(self):
        return {"alpha": self.alpha,
                "n1": [dict(c) for c in self.n1],
                "n2": [{str(y): dict(c) for y, c in d.items()} for d in self.n2],
                "n3": [{("%d,%d" % k if len(k) == 2 else "%d" % k[0]): dict(c) for k, c in d.items()} for d in self.n3]}

    @staticmethod
    def from_json(obj):
        m = Model(obj["alpha"])
        for s in range(4):
            m.n1[s].update({int(k): v for k, v in obj["n1"][s].items()})
            for y, c in obj["n2"][s].items():
                m.n2[s][int(y)].update({int(k): v for k, v in c.items()})
            for k, c in obj["n3"][s].items():
                parts = tuple(int(p) for p in k.split(","))
                m.n3[s][parts].update({int(z): v for z, v in c.items()})
        return m


def fit(training, volume, alpha):
    """training: list of (policy_index, xs, ys); the first `volume` episodes of each policy."""
    m = Model(alpha)
    seen = collections.Counter()
    for s, xs, ys in training:
        if seen[s] < volume:
            m.add(s, xs, ys)
            seen[s] += 1
    return m


class LearnedRef(G.Reference):
    """The interface's model of itself is its own Numogram (as before); its model of the partner is the learned table."""

    def __init__(self, model, kappa_a=G.KAPPA_A):
        G.Reference.__init__(self, 1.0, kappa_a)
        self.model = model

    def b_row(self, stance, x_prev, y):
        return self.model.row(G.STANCES.index(stance), x_prev, y)


class Filter3(object):
    """The stance filter of GOAL-RESPONSE-2 with the learned partner rows, a known starting zone and no re-seating. Causal: predict(y) then update(likelihood)."""

    def __init__(self, ref, hazard=0.0, fixed_stance=None):
        self.ref, self.hazard = ref, (0.0 if fixed_stance is not None else hazard)
        prior = [0.25] * 4 if fixed_stance is None else [1.0 if i == fixed_stance else 0.0 for i in range(4)]
        self.belief = [[prior[s] if x == INIT_ZONE else 0.0 for x in range(G.ZONES)] for s in range(4)]
        self._pending = None

    def predict(self, y):
        h = self.hazard
        rows = {}
        for s2 in range(4):
            for xp in range(G.ZONES):
                if any(self.belief[s][xp] > 0.0 for s in range(4)):
                    rows[(s2, xp)] = self.ref.b_row(G.STANCES[s2], xp, y)
        joint = [[0.0] * G.ZONES for _ in range(4)]
        for s2 in range(4):
            for s in range(4):
                t = (1.0 - h) if s == s2 else h / 3.0
                if t == 0.0:
                    continue
                for xp in range(G.ZONES):
                    w = self.belief[s][xp] * t
                    if w == 0.0:
                        continue
                    row = rows[(s2, xp)]
                    j = joint[s2]
                    for x in range(G.ZONES):
                        j[x] += w * row[x]
        self._pending = joint
        pred = [sum(joint[s][x] for s in range(4)) for x in range(G.ZONES)]
        z = sum(pred)
        return [v / z for v in pred]

    def update(self, likelihood):
        joint = self._pending
        post = [[joint[s][x] * likelihood[x] for x in range(G.ZONES)] for s in range(4)]
        z = sum(sum(r) for r in post)
        if z <= 0:
            post, z = joint, sum(sum(r) for r in joint)
        self.belief = [[v / z for v in r] for r in post]

    def stance_posterior(self):
        m = [sum(self.belief[s]) for s in range(4)]
        z = sum(m)
        return [v / z for v in m]


def read_episode3(events, ref, hazard, mode, symbols=None, fixed_stance=None):
    f = Filter3(ref, hazard, fixed_stance)
    predictive, trace = [], []
    for t, ev in enumerate(events):
        predictive.append(f.predict(int(ev["origin"])))
        if mode == "field":
            lik = G.field_likelihood(ev)
        elif mode == "path":
            lik = G.path_likelihood(ev, ref)
        else:
            lik = G.one_hot(symbols[t])
        f.update(lik)
        trace.append(f.stance_posterior())
    return predictive, trace
