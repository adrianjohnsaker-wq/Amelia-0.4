"""DEVELOPMENT ONLY (unregistered): sequential next-response prediction on the first pilot's machinery (programmed source), with
 - the pilot's own hard decoder read as a predictor,
 - a soft (posterior) predictor from the Numogram's probability field ("virtual") and from the sampled gates ("actual"),
 - habit baselines (first synthesis), a retained-vs-reset memory control, and a past-perturbation kernel (second synthesis).
Imports the first pilot's run.py unchanged."""
import sys, os, json, math, random, importlib, collections, time
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
PILOT = os.path.join(REPO, 'experiments', 'numogram_blind_20261127')      # the first pilot's own files, verbatim (see PILOT_BASELINE_BLOBS.txt)
sys.path.insert(0, REPO); sys.path.insert(0, PILOT); sys.path.insert(0, HERE)
import run as R   # first pilot's module: Numogram, P312AssayCore, ProcessFieldMemory, decoder, WORDS, NEUTRAL, calibrate, step_system, replay
WORDS = R.WORDS

def episode(seed, goal, rng, steps=8):
    importlib.reload(R.ProcessFieldMemory)
    R.ProcessFieldMemory = sys.modules['ProcessFieldMemory']
    system = R.Numogram.TensorBasedNumogramSystem(seed=seed, dimension=3)
    origin = 3; ev = []; words = []; chal = []; origins = []
    for t in range(steps):
        c = (origin + rng.randrange(4)) % 4
        w = WORDS[(goal + c) % 4]
        allowed, _ = R.step_system(system, origin, w, c)
        ev.append(allowed); words.append(w); chal.append(c); origins.append(origin)
        origin = allowed['destination']
    return {'seed': seed, 'goal': goal, 'events': ev, 'words': words, 'challenges': chal, 'origins': origins}

def reset_events(ep):
    """Same words, challenges and origins, but the Numogram and its memory are rebuilt before every step (no carry-over)."""
    out = []
    for t in range(len(ep['words'])):
        importlib.reload(R.ProcessFieldMemory); R.ProcessFieldMemory = sys.modules['ProcessFieldMemory']
        system = R.Numogram.TensorBasedNumogramSystem(seed=ep['seed'], dimension=3)
        allowed, _ = R.step_system(system, ep['origins'][t], ep['words'][t], ep['challenges'][t])
        out.append(allowed)
    return out

def costs(cal, events):
    """Per step and goal: probability-field squared cost and gate log-score (the pilot decoder's two readers)."""
    out = []
    for e in events:
        o, d, c = int(e['origin']), int(e['destination']), int(e['challenge'])
        diff = [float(a) - float(b) for a, b in zip(e['probabilities'], e['neutral_probabilities'])]
        pc, gl = [], []
        for g in range(4):
            code = (g + c) % 4
            proto = cal['delta_means'][o][code]
            pc.append(sum((diff[i] - float(proto[i])) ** 2 for i in range(10)))
            gl.append(math.log(max(1e-12, float(cal['transition_means'][o][code][d]))))
        out.append((pc, gl))
    return out

def softmax(v):
    m = max(v); ex = [math.exp(x - m) for x in v]; s = sum(ex); return [x / s for x in ex]

def predict_word(post, c, eps=1e-3):
    p = [0.0] * 4
    for g in range(4): p[WORDS.index(WORDS[(g + c) % 4])] += post[g]
    return [(1 - eps) * x + eps / 4 for x in p]

def score_stream(ep, cs, tau, lam):
    """For steps 2..8: predict the word before it arrives from evidence of steps < t; return (logloss bits, correct) per step."""
    res = []; cumc = [0.0] * 4; cumg = [0.0] * 4
    for t in range(len(ep['words'])):
        if t == 0: post = [0.25] * 4
        else: post = softmax([-cumc[g] / tau + lam * cumg[g] for g in range(4)])
        p = predict_word(post, ep['challenges'][t]); w = WORDS.index(ep['words'][t])
        res.append((-math.log2(p[w]), int(max(range(4), key=lambda i: p[i]) == w)))
        pc, gl = cs[t]
        for g in range(4): cumc[g] += pc[g]; cumg[g] += gl[g]
    return res

def direct_stream(ep):
    res = []; alive = set(range(4))
    for t in range(len(ep['words'])):
        post = [1.0 / len(alive) if g in alive else 0.0 for g in range(4)]
        p = predict_word(post, ep['challenges'][t]); w = WORDS.index(ep['words'][t])
        res.append((-math.log2(p[w]), int(max(range(4), key=lambda i: p[i]) == w)))
        alive = {g for g in alive if WORDS[(g + ep['challenges'][t]) % 4] == ep['words'][t]}
    return res

def habit_streams(ep):
    """First synthesis: contraction of repetition. (a) unconditional word frequencies; (b) response given the same challenge before."""
    ra, rb = [], []; fa = collections.Counter(); fb = collections.defaultdict(collections.Counter)
    for t in range(len(ep['words'])):
        w = WORDS.index(ep['words'][t]); c = ep['challenges'][t]
        pa = [(fa[i] + 1) / (t + 4) for i in range(4)]
        nb = sum(fb[c].values()); pb = [(fb[c][i] + 1) / (nb + 4) for i in range(4)]
        ra.append((-math.log2(pa[w]), int(max(range(4), key=lambda i: pa[i]) == w)))
        rb.append((-math.log2(pb[w]), int(max(range(4), key=lambda i: pb[i]) == w)))
        fa[w] += 1; fb[c][w] += 1
    return ra, rb

def hard_stream(ep, cs, eps=1e-3):
    """The pilot decoder read as a predictor: after each step, argmin of cumulative probability cost; predict that goal's word."""
    res = []; cumc = [0.0] * 4
    for t in range(len(ep['words'])):
        g = 0 if t == 0 else min(range(4), key=lambda i: cumc[i])
        post = [1.0 if i == g else 0.0 for i in range(4)] if t > 0 else [0.25] * 4
        p = predict_word(post, ep['challenges'][t], eps); w = WORDS.index(ep['words'][t])
        res.append((-math.log2(p[w]), int(max(range(4), key=lambda i: p[i]) == w)))
        for i in range(4): cumc[i] += cs[t][0][i]
    return res

def summarise(streams, label):
    n = len(streams); steps = len(streams[0])
    ll = [sum(s[t][0] for s in streams) / n for t in range(steps)]; ac = [sum(s[t][1] for s in streams) / n for t in range(steps)]
    print('%-34s logloss/step %s | steps2-8 mean %.3f bits | acc %s' % (label, ' '.join('%.2f' % x for x in ll), sum(ll[1:]) / (steps - 1), ' '.join('%.2f' % x for x in ac)))
    return sum(ll[1:]) / (steps - 1)

if __name__ == '__main__':
    NDEV = int(sys.argv[1]) if len(sys.argv) > 1 else 60; NTEST = int(sys.argv[2]) if len(sys.argv) > 2 else 120
    t0 = time.time(); cal = R.calibrate(); print('calibration sha', R.sha_text(R.canonical(cal)), '(%.1f s)' % (time.time() - t0))
    rng = random.Random(777)
    def make(n, base):
        eps = []
        for i in range(n):
            ep = episode(base + i * 7919, rng.randrange(4), rng); eps.append(ep)
        return eps
    dev = make(NDEV, 31000000); test = make(NTEST, 52000000)
    for ep in dev + test:
        ep['cs'] = costs(cal, ep['events'])
        ep['cs_reset'] = costs(cal, reset_events(ep))
        donor = None
    # controls: neutral (no signal) and yoked (another episode's words, this episode's challenges and seed)
    def controls(eps):
        for i, ep in enumerate(eps):
            donor = eps[(i + 1) % len(eps)]
            ne, _ = R.replay(ep['seed'], ep['challenges'], [R.NEUTRAL] * 8); ye, _ = R.replay(ep['seed'], ep['challenges'], donor['words'])
            ep['cs_neutral'] = costs(cal, ne); ep['cs_yoked'] = costs(cal, ye)
    controls(dev); controls(test)
    # fit temperature tau and gate weight on the development set (soft predictor), then freeze
    best = None
    for tau in (0.0005, 0.001, 0.002, 0.004, 0.008, 0.016, 0.03, 0.06, 0.12):
        for lam in (0.0, 0.25, 1.0):
            m = sum(sum(x[0] for x in score_stream(ep, ep['cs'], tau, lam)[1:]) for ep in dev) / (len(dev) * 7)
            if best is None or m < best[0]: best = (m, tau, lam)
    print('development fit: tau=%g lambda=%g (dev log-loss %.3f bits/step)' % (best[1], best[2], best[0])); tau, lam = best[1], best[2]
    # probability-field-only (virtual) and gates-only (actual) with the same temperature
    print('--- TEST (n=%d episodes, 8 steps; step 1 is unpredictable by construction) ---' % len(test))
    summarise([[(2.0, 0)] * 8 for _ in test][:1] * len(test), 'uniform (no information)')
    ha = [habit_streams(ep) for ep in test]
    summarise([a for a, b in ha], 'habit: word frequency')
    summarise([b for a, b in ha], 'habit: same-challenge repetition')
    summarise([direct_stream(ep) for ep in test], 'direct reading of the symbols (ceiling)')
    summarise([hard_stream(ep, ep['cs']) for ep in test], 'pilot decoder as predictor (hard)')
    summarise([score_stream(ep, ep['cs'], tau, 0.0) for ep in test], 'Numogram field, soft (virtual only)')
    summarise([score_stream(ep, ep['cs'], tau, lam) for ep in test], 'Numogram field + gates, soft')
    summarise([score_stream(ep, [(a, [0, 0, 0, 0]) for a, b in ep['cs']], 1e9, 1.0)[:] if False else score_stream(ep, [([0, 0, 0, 0], b) for a, b in ep['cs']], tau, 1.0) for ep in test], 'sampled gates only, soft (actual)')
    summarise([score_stream(ep, ep['cs_reset'], tau, 0.0) for ep in test], 'field, memory reset every step')
    summarise([score_stream(ep, ep['cs_neutral'], tau, 0.0) for ep in test], 'field, no-signal control')
    summarise([score_stream(ep, ep['cs_yoked'], tau, 0.0) for ep in test], 'field, yoked control')
    print('(%.0f s)' % (time.time() - t0))
