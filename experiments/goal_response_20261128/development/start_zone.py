"""DEVELOPMENT ONLY: the first pilot starts the Numogram in zone 3, inside the absorbing Warp {3,6}. How does reading change if it starts in the Time-Circuit?"""
import sys, math, random, importlib, collections
sys.argv = [sys.argv[0]]
import seq_predict as S
R = S.R; WORDS = S.WORDS

def episode_from(seed, goal, rng, start, steps=8):
    importlib.reload(R.ProcessFieldMemory); R.ProcessFieldMemory = sys.modules['ProcessFieldMemory']
    system = R.Numogram.TensorBasedNumogramSystem(seed=seed, dimension=3)
    origin = start; ev = []; words = []; chal = []; origins = []
    for t in range(steps):
        c = (origin + rng.randrange(4)) % 4; w = WORDS[(goal + c) % 4]
        allowed, _ = R.step_system(system, origin, w, c)
        ev.append(allowed); words.append(w); chal.append(c); origins.append(origin); origin = allowed['destination']
    return {'seed': seed, 'goal': goal, 'events': ev, 'words': words, 'challenges': chal, 'origins': origins}

def word_acc(cal, ep, tau_w):
    acc = 0; ll = 0.0
    for t, e in enumerate(ep['events']):
        o = int(e['origin']); diff = [float(a) - float(b) for a, b in zip(e['probabilities'], e['neutral_probabilities'])]
        d = [sum((diff[i] - float(cal['delta_means'][o][w][i])) ** 2 for i in range(10)) for w in range(4)]
        q = S.softmax([-x / tau_w for x in d]); w = WORDS.index(ep['words'][t])
        acc += int(max(range(4), key=lambda i: q[i]) == w); ll += -math.log2(max(1e-9, q[w]))
    return acc / len(ep['events']), ll / len(ep['events'])

if __name__ == '__main__':
    cal = R.calibrate(); rng = random.Random(31)
    # how separable are the four words at each origin, under the calibration prototypes (distance between prototypes)?
    print('mean pairwise distance between the four words\' prototype deltas, by origin (bigger = easier to tell apart); number of exits:')
    mask = R.Numogram.MinimalBaseNumogram.TOPOLOGY_MASK
    for o in range(10):
        ds = []
        for a in range(4):
            for b in range(a + 1, 4):
                ds.append(math.sqrt(sum((cal['delta_means'][o][a][i] - cal['delta_means'][o][b][i]) ** 2 for i in range(10))))
        print('  origin %d exits %d   %.4f' % (o, sum(1 for x in mask[o] if x), sum(ds) / len(ds)))
    for start in (3, 1, 7, 2):
        tauw = 0.0002; accs = []; lls = []; visited = collections.Counter(); warp_by = []
        for i in range(80):
            ep = episode_from(31000000 + i * 7919, rng.randrange(4), rng, start)
            a, l = word_acc(cal, ep, tauw); accs.append(a); lls.append(l); visited.update(ep['origins'])
            first = next((t for t, o in enumerate(ep['origins']) if o in (3, 6)), None); warp_by.append(first)
        entered = [w for w in warp_by if w is not None]
        print('start zone %d: single-step word accuracy %.3f (chance .25), log-loss %.3f bits; steps spent in Warp %.0f%%; episodes entering the Warp %d/80' %
              (start, sum(accs) / len(accs), sum(lls) / len(lls), 100 * (visited[3] + visited[6]) / sum(visited.values()), len(entered)))
