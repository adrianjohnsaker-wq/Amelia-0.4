"""GOAL-RESPONSE-2: shared library (design: DESIGN.md; registration: REGISTRATION.md).

Python 3.8 compatible. The 0.4 tensor Numogram is imported unchanged from the repository root. A is the interface, B the live lineage.
Everything here is a function of the registered constants below and of the 0.4 source; no function reads a stance, a source zone, or a hash
unless its docstring says it is run by a process that may (the source, the symbol reader, the bridge)."""
import collections
import hashlib
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

ZONES = 10
TIME_CIRCUIT = (1, 2, 4, 5, 7, 8)
WARP = (3, 6)
STANCES = ('attend', 'complement', 'avoid', 'indifferent')

# Registered constants (REGISTRATION.md). The fitted ones live in CONSTANTS_FITTED.json, written by the pilot's training step and sealed.
STEPS = 24
KAPPA_B = 1.0          # the partner's cue strength
KAPPA_A = 0.35         # the interface's cue strength (QUATERMASS's)
DELAY = 6              # the delayed partner
WINDOW = 6             # the content-scrambled partner permutes within windows of this length
EPS = 1e-3             # likelihood floor of an observation that contradicts the hypothesis
EXPECTED_BLOBS = {"Numogram.py": "7b2707d285f8bb4498d5830a120e976dc9f12eed",
                  "FullNumogram.py": "abe5ef6f96d7d18c5d77691b97a23d50f5149d05",
                  "ProcessFieldMemory.py": "22242425a36effb6361c9a08d8feb93e216445db",
                  "P312AssayCore.py": "d66558307259928c0fdc58a0d2f159671ccab4f7"}
EVENT_KEYS = ("origin", "destination", "probabilities", "neutral_probabilities", "challenge")
TRIAL_KEYS = ("case_id", "condition", "events")


def canonical(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha_text(x):
    return hashlib.sha256(x.encode("utf-8")).hexdigest()


def git_blob(path):
    data = open(path, "rb").read()
    return hashlib.sha1(("blob " + str(len(data)) + "\0").encode() + data).hexdigest()


def verify_sources():
    for name, expected in EXPECTED_BLOBS.items():
        if git_blob(os.path.join(REPO, name)) != expected:
            raise RuntimeError("0.4 source blob mismatch: " + name)


def load_numogram():
    import Numogram  # noqa: E402  (the 0.4 source, unchanged)
    if Numogram.torch is None:
        raise RuntimeError("the actual 0.4 TensorBasedNumogramSystem needs Torch; no surrogate is permitted")
    return Numogram


def topology():
    import importlib.util
    spec = importlib.util.spec_from_file_location("FullNumogram", os.path.join(REPO, "FullNumogram.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return [[bool(v) for v in row] for row in module.FULL_NUMOGRAM_TOPOLOGY_MASK]


MASK = topology()


def exits(zone):
    return [z for z in range(ZONES) if MASK[zone][z]]


def field(bias):
    return {"schema": "amelia-p3.10-input-field-v1", "zone_bias": list(bias), "input_digest": "goal-response-2"}


NEUTRAL = field([0.0] * ZONES)


def cue_bias(stance, zone, kappa):
    """The stance-shaped cue a partner receives when the interface is in `zone`."""
    b = [0.0] * ZONES
    if stance == "attend":
        b[zone] = kappa
    elif stance == "complement":
        b[9 - zone] = kappa
    elif stance == "avoid":
        b[zone] = -kappa
    return b


def a_cue(zone, kappa):
    b = [0.0] * ZONES
    b[zone] = kappa
    return field(b)


def softmax_norm(v):
    s = sum(v)
    return [x / s for x in v] if s > 0 else [1.0 / len(v)] * len(v)


def log2(x):
    return math.log(max(x, 1e-12)) / math.log(2.0)


# ---------------------------------------------------------------- the reference model: a fresh 0.4 Numogram, used by readers as their model of an other

class Reference(object):
    """A fresh Numogram (seed 0) that readers use as the model of the other and as the model of themselves. Pure: only predict_transitions is called."""

    def __init__(self, kappa_b=KAPPA_B, kappa_a=KAPPA_A):
        Numogram = load_numogram()
        self.system = Numogram.TensorBasedNumogramSystem(seed=0, dimension=3)
        self.kappa_b, self.kappa_a = kappa_b, kappa_a
        self._b = {}
        self._a = {}

    def _row(self, zone, bias):
        p, fb = self.system.predict_transitions(zone, field(bias))
        if fb:
            p, _ = self.system.predict_transitions(zone, NEUTRAL)
        return [float(v) for v in p.tolist()]

    def b_row(self, stance, x_prev, y):
        """B's next-zone distribution from x_prev, when the interface is at y, under `stance`."""
        key = (stance, x_prev, y)
        if key not in self._b:
            self._b[key] = self._row(x_prev, cue_bias(stance, y, self.kappa_b))
        return self._b[key]

    def a_row(self, y, x):
        """The interface's own next-zone distribution from y when a cue toward x arrives (x None: no cue)."""
        key = (y, x)
        if key not in self._a:
            b = [0.0] * ZONES
            if x is not None:
                b[x] = self.kappa_a
            self._a[key] = self._row(y, b)
        return self._a[key]


# ---------------------------------------------------------------- what the interface's field says about the partner's zone

def field_likelihood(event, eps=EPS):
    """Likelihood over B's zone x given only the interface's field: the cue changes A's row at exactly one exit, so where it did is where B was.
    No change means B's zone is not an exit of A's zone. Uses only the whitelisted event."""
    y = int(event["origin"])
    pc, pn = event["probabilities"], event["neutral_probabilities"]
    ex = set(exits(y))
    moved = max(abs(a - b) for a, b in zip(pc, pn)) > 1e-6
    if moved:
        best, hat = None, None
        for z in ex:
            if pn[z] > 0:
                r = pc[z] / pn[z]
                if best is None or r > best:
                    best, hat = r, z
        return [1.0 if x == hat else eps for x in range(ZONES)]
    return [eps if x in ex else 1.0 for x in range(ZONES)]


def path_likelihood(event, ref, eps=EPS):
    """Likelihood over B's zone x given only where the interface went (its sampled path), through the model of itself."""
    y, y2 = int(event["origin"]), int(event["destination"])
    out = [ref.a_row(y, x)[y2] for x in range(ZONES)]
    m = max(out)
    return [max(v / m, eps) for v in out] if m > 0 else [1.0] * ZONES


# ---------------------------------------------------------------- the stance filter (a hidden-Markov reading of the other through the reader's own Numogram)

class Filter(object):
    """Joint belief over (stance, B's zone). Causal by construction: predict(y) uses only the cue about to be sent; update() takes the evidence of that step.
    hazard: chance per step that B's stance has switched (0 for a fixed stance). reseat: B is re-seated in a Time-Circuit zone after entering the Warp (a declared rule)."""

    def __init__(self, ref, delta, hazard=0.0, reseat=False, fixed_stance=None):
        """fixed_stance: the index of the only stance the reader allows (3, indifferent, is the cue-blind, structure-only reader: B moves by its own gates and nothing else)."""
        self.ref, self.delta, self.hazard, self.reseat = ref, delta, hazard, reseat
        prior = [0.25] * 4 if fixed_stance is None else [1.0 if i == fixed_stance else 0.0 for i in range(4)]
        if fixed_stance is not None:
            self.hazard = 0.0
        self.belief = [[prior[s] * (1.0 / len(TIME_CIRCUIT) if x in TIME_CIRCUIT else 0.0) for x in range(ZONES)] for s in range(4)]
        self._pending = None

    def _p(self, s, x_prev, y):
        if self.reseat and x_prev in WARP:
            row = [0.0] * ZONES
            for z in TIME_CIRCUIT:
                r = self.ref.b_row(STANCES[s], z, y)
                for i in range(ZONES):
                    row[i] += r[i] / len(TIME_CIRCUIT)
        else:
            row = self.ref.b_row(STANCES[s], x_prev, y)
        d = self.delta
        return [(1.0 - d) * v + d / ZONES for v in row]

    def predict(self, y):
        """The distribution of B's next zone given everything before this step and the cue y. Stores the joint prediction for update()."""
        h = self.hazard
        marg = [sum(self.belief[s]) for s in range(4)]
        joint = [[0.0] * ZONES for _ in range(4)]
        for s2 in range(4):
            for s in range(4):
                t = (1.0 - h) if s == s2 else h / 3.0
                if t == 0.0:
                    continue
                for xp in range(ZONES):
                    w = self.belief[s][xp] * t
                    if w == 0.0:
                        continue
                    row = self._p(s2, xp, y)
                    for x in range(ZONES):
                        joint[s2][x] += w * row[x]
        self._pending = joint
        pred = [sum(joint[s][x] for s in range(4)) for x in range(ZONES)]
        z = sum(pred)
        return [v / z for v in pred]

    def update(self, likelihood):
        joint = self._pending
        post = [[joint[s][x] * likelihood[x] for x in range(ZONES)] for s in range(4)]
        z = sum(sum(r) for r in post)
        if z <= 0:
            post, z = joint, sum(sum(r) for r in joint)
        self.belief = [[v / z for v in r] for r in post]

    def stance_posterior(self):
        m = [sum(self.belief[s]) for s in range(4)]
        z = sum(m)
        return [v / z for v in m]


def one_hot(x, eps=EPS):
    return [1.0 if i == x else eps for i in range(ZONES)]


def read_episode(events, ref, delta, hazard, reseat, mode, symbols=None, fixed_stance=None):
    """Run a reader over one episode. mode: 'field' (the interface's field), 'path' (its sampled path) or 'symbols' (the partner's zones, given in `symbols`).
    Returns the predictive distribution before each step and the stance posterior after each step."""
    f = Filter(ref, delta, hazard, reseat, fixed_stance)
    predictive, trace = [], []
    for t, ev in enumerate(events):
        predictive.append(f.predict(int(ev["origin"])))
        if mode == "field":
            lik = field_likelihood(ev)
        elif mode == "path":
            lik = path_likelihood(ev, ref)
        else:
            lik = one_hot(symbols[t])
        f.update(lik)
        trace.append(f.stance_posterior())
    return predictive, trace


def habit_predictive(symbols):
    """The contraction of repetition (first synthesis): what followed the last zone earlier in this episode, Laplace-smoothed over ten zones."""
    counts = collections.defaultdict(collections.Counter)
    out, prev = [], None
    for x in symbols:
        if prev is None:
            out.append([1.0 / ZONES] * ZONES)
        else:
            c = counts[prev]
            n = sum(c.values())
            out.append([(c[z] + 1.0) / (n + ZONES) for z in range(ZONES)])
        if prev is not None:
            counts[prev][x] += 1
        prev = x
    return out


def logloss(predictive, symbols, start=1):
    """Mean bits per step over steps start.. (step 1 is unpredictable by construction)."""
    vals = [-log2(max(predictive[t][symbols[t]], 1e-6)) for t in range(start, len(symbols))]
    return sum(vals) / len(vals)


# ---------------------------------------------------------------- statistics

def corrected_cmi(xs, ys, zs, shifts=20):
    """I(X_t ; Y_t | X_{t-1}) in bits minus the mean over circular shifts of Y; and whether it exceeds every surrogate. Streams are pooled over episodes."""
    def cmi(x, y, z):
        n = len(x)
        c3 = collections.Counter(zip(x, y, z))
        cxz = collections.Counter(zip(x, z))
        cyz = collections.Counter(zip(y, z))
        cz = collections.Counter(z)
        return sum((v / n) * math.log(v * cz[zz] / (cxz[(xx, zz)] * cyz[(yy, zz)])) for (xx, yy, zz), v in c3.items()) / math.log(2.0)
    n = len(xs)
    g = cmi(xs, ys, zs)
    sh = []
    for j in range(shifts):
        k = (n // 7 + 211 * (j + 1)) % n
        sh.append(cmi(xs, ys[k:] + ys[:k], zs))
    return g - sum(sh) / len(sh), g > max(sh)
