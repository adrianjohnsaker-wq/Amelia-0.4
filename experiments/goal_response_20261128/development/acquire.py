"""DEVELOPMENT ONLY (unregistered): rung R1, taught symbols but a HIDDEN code. The source answers WORDS[perm[(goal+challenge)%4]] with perm unknown to the reader.
The reader classifies each response word from the Numogram's field (taught prototypes), and learns the code from revealed goals, episode after episode.
Learning curve of next-response log-loss across episodes = how fast an unfamiliar code is organised."""
import sys, math, random, importlib, collections, itertools
sys.argv = [sys.argv[0]]
import seq_predict as S
R = S.R; WORDS = S.WORDS

def episode_perm(seed, goal, perm, rng, steps=8):
    importlib.reload(R.ProcessFieldMemory); R.ProcessFieldMemory = sys.modules['ProcessFieldMemory']
    system = R.Numogram.TensorBasedNumogramSystem(seed=seed, dimension=3)
    origin = 3; ev = []; wi = []; chal = []
    for t in range(steps):
        c = (origin + rng.randrange(4)) % 4; w = perm[(goal + c) % 4]
        allowed, _ = R.step_system(system, origin, WORDS[w], c)
        ev.append(allowed); wi.append(w); chal.append(c); origin = allowed['destination']
    return {'events': ev, 'word_idx': wi, 'challenges': chal, 'goal': goal}

def word_posteriors(cal, events, tau_w):
    out = []
    for e in events:
        o = int(e['origin']); diff = [float(a) - float(b) for a, b in zip(e['probabilities'], e['neutral_probabilities'])]
        d = [sum((diff[i] - float(cal['delta_means'][o][w][i])) ** 2 for i in range(10)) for w in range(4)]
        out.append(S.softmax([-x / tau_w for x in d]))
    return out

def learner_stream(ep, q, M):
    """Predict each word before it arrives, from the learned code M[k][w] (counts) and the word posteriors q of earlier steps."""
    res = []; logpost = [0.0] * 4
    for t in range(8):
        post = S.softmax(logpost); c = ep['challenges'][t]
        pw = [0.0] * 4
        for g in range(4):
            k = (g + c) % 4; tot = sum(M[k])
            for w in range(4): pw[w] += post[g] * M[k][w] / tot
        pw = [(1 - 1e-3) * x + 1e-3 / 4 for x in pw]; w = ep['word_idx'][t]
        res.append(-math.log2(pw[w]))
        for g in range(4):
            k = (g + c) % 4; tot = sum(M[k]); logpost[g] += math.log(max(1e-12, sum(q[t][v] * M[k][v] / tot for v in range(4))))
    return res

def update(M, ep, q):
    for t in range(8):
        k = (ep['goal'] + ep['challenges'][t]) % 4
        for w in range(4): M[k][w] += q[t][w]

if __name__ == '__main__':
    cal = R.calibrate(); rng = random.Random(9090); perms = list(itertools.permutations(range(4)))
    # fit the single-step word classifier temperature on development episodes of the identity code
    dev = [episode_perm(71000000 + i * 7919, rng.randrange(4), (0, 1, 2, 3), rng) for i in range(60)]
    best = None
    for tau_w in (0.0002, 0.0005, 0.001, 0.002, 0.004, 0.008):
        ll = 0.0; n = 0; acc = 0
        for ep in dev:
            for t, qv in enumerate(word_posteriors(cal, ep['events'], tau_w)):
                ll += -math.log2(max(1e-9, qv[ep['word_idx'][t]])); n += 1; acc += int(max(range(4), key=lambda i: qv[i]) == ep['word_idx'][t])
        if best is None or ll / n < best[0]: best = (ll / n, tau_w, acc / n)
    tau_w = best[1]; print('word classifier: tau_w=%g, single-step word log-loss %.3f bits, accuracy %.3f (chance 0.25)' % (tau_w, best[0], best[2]))
    RUNS, EPS = 12, 48
    curve = [[] for _ in range(EPS)]; curve_direct = [[] for _ in range(EPS)]; hab = [[] for _ in range(EPS)]; first_good = []
    for run in range(RUNS):
        perm = perms[rng.randrange(24)]; M = [[1.0] * 4 for _ in range(4)]; Md = [[1.0] * 4 for _ in range(4)]
        good = None
        for i in range(EPS):
            ep = episode_perm(83000000 + run * 100003 + i * 7919, rng.randrange(4), perm, rng)
            q = word_posteriors(cal, ep['events'], tau_w)
            ls = learner_stream(ep, q, M); m = sum(ls[1:]) / 7; curve[i].append(m)
            qd = [[1.0 if w == ep['word_idx'][t] else 0.0 for w in range(4)] for t in range(8)]       # a reader that sees the symbols
            curve_direct[i].append(sum(learner_stream(ep, qd, Md)[1:]) / 7)
            # habit: same-challenge repetition inside the episode (no learning across episodes)
            fb = collections.defaultdict(collections.Counter); hl = []
            for t in range(8):
                c = ep['challenges'][t]; w = ep['word_idx'][t]; nb = sum(fb[c].values()); p = (fb[c][w] + 1) / (nb + 4); hl.append(-math.log2(p)); fb[c][w] += 1
            hab[i].append(sum(hl[1:]) / 7)
            update(M, ep, q); update(Md, ep, qd)
            if good is None and m < 1.0: good = i + 1
        first_good.append(good)
    print('hidden code (a random permutation of the four taught words), %d runs x %d episodes; next-response log-loss, bits/step over steps 2-8' % (RUNS, EPS))
    print('episodes   field reader   symbol reader   habit(same challenge, within episode)')
    for a, b in ((1, 1), (2, 2), (3, 4), (5, 8), (9, 16), (17, 32), (33, 48)):
        f = lambda c: sum(sum(c[i]) / RUNS for i in range(a - 1, b)) / (b - a + 1)
        print('%3d-%-3d     %.3f          %.3f           %.3f' % (a, b, f(curve), f(curve_direct), f(hab)))
    print('first episode at which the field reader is below 1 bit/step: %s' % sorted([g if g else 99 for g in first_good]))
