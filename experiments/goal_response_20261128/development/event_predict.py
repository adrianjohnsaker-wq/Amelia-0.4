"""DEVELOPMENT ONLY (unregistered): the third synthesis. The hidden goal switches once at an unannounced step (a caesura).
Predictors differ in how they treat the past: accumulate without forgetting (habit), forget exponentially, or carry an explicit event hazard."""
import sys, math, random, importlib, collections
sys.argv = [sys.argv[0]]
import seq_predict as S
R = S.R; WORDS = S.WORDS

def episode_switch(seed, g1, g2, switch_after, rng, steps=16):
    importlib.reload(R.ProcessFieldMemory); R.ProcessFieldMemory = sys.modules['ProcessFieldMemory']
    system = R.Numogram.TensorBasedNumogramSystem(seed=seed, dimension=3)
    origin = 3; ev = []; words = []; chal = []; origins = []; goals = []
    for t in range(steps):
        g = g1 if t < switch_after else g2
        c = (origin + rng.randrange(4)) % 4; w = WORDS[(g + c) % 4]
        allowed, _ = R.step_system(system, origin, w, c)
        ev.append(allowed); words.append(w); chal.append(c); origins.append(origin); goals.append(g)
        origin = allowed['destination']
    return {'seed': seed, 'events': ev, 'words': words, 'challenges': chal, 'origins': origins, 'goals': goals, 'switch_after': switch_after}

def stream(ep, cs, tau, mode, param):
    """mode: 'accumulate' | 'forget' (param = decay per step) | 'hazard' (param = switch probability per step)."""
    out = []; post = [0.25] * 4; logacc = [0.0] * 4
    for t in range(len(ep['words'])):
        p = S.predict_word(post, ep['challenges'][t]); w = WORDS.index(ep['words'][t])
        out.append((-math.log2(p[w]), int(max(range(4), key=lambda i: p[i]) == w), max(range(4), key=lambda i: post[i])))
        ll = [-cs[t][0][g] / tau for g in range(4)]
        if mode == 'accumulate':
            logacc = [logacc[g] + ll[g] for g in range(4)]; post = S.softmax(logacc)
        elif mode == 'forget':
            logacc = [param * logacc[g] + ll[g] for g in range(4)]; post = S.softmax(logacc)
        else:   # hazard: forward step of a switching model, with switch probability `param` to a uniformly chosen different goal
            pred = [(1 - param) * post[g] + param * (1 - post[g]) / 3 for g in range(4)]
            nxt = S.softmax([math.log(max(1e-300, pred[g])) + ll[g] for g in range(4)]); post = nxt
    return out

if __name__ == '__main__':
    N = 80; tau = 0.0005; rng = random.Random(4242); cal = R.calibrate()
    eps = []
    for i in range(N):
        g1 = rng.randrange(4); g2 = (g1 + 1 + rng.randrange(3)) % 4; sw = 5 + rng.randrange(7)   # switch after step 5..11 of 16
        ep = episode_switch(61000000 + i * 7919, g1, g2, sw, rng); ep['cs'] = S.costs(cal, ep['events']); eps.append(ep)
    print('N=%d episodes of 16 steps; goal switches once after a random step in 5..11 (hidden); tau=%g' % (N, tau))
    print('%-26s %14s %14s %12s %12s' % ('predictor', 'before switch', 'after (1-4)', 'latency', 'never found'))
    for label, mode, param in (('accumulate (no forgetting)', 'accumulate', 0), ('forget 0.7 per step', 'forget', 0.7), ('forget 0.5 per step', 'forget', 0.5), ('event hazard 0.05', 'hazard', 0.05), ('event hazard 0.15', 'hazard', 0.15)):
        pre, post_, lat, miss = [], [], [], 0
        for ep in eps:
            s = stream(ep, ep['cs'], tau, mode, param); sw = ep['switch_after']
            pre += [x[0] for x in s[2:sw]]; post_ += [x[0] for x in s[sw:sw + 4]]
            g2 = ep['goals'][-1]; found = next((t - sw for t in range(sw, 16) if s[t][2] == g2), None)
            if found is None: miss += 1
            else: lat.append(found)
        print('%-26s %11.3f bits %11.3f bits %9.2f st %9d/%d' % (label, sum(pre) / len(pre), sum(post_) / len(post_), (sum(lat) / len(lat)) if lat else float('nan'), miss, N))
