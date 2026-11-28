"""DEVELOPMENT ONLY (unregistered): can the partner's private stance be read from its zone path alone (the ceiling for any reader that sees the symbols)?
Two readers: (1) a TABLE reader that learns P(X_t | X_{t-1}, Y_t, stance) from labelled training episodes (the code is acquired); (2) a MODEL reader that uses a
fresh 0.4 Numogram as its own model of the other: for each stance it asks what that Numogram would do at X_{t-1} under that stance's cue (interpretation through its own structure)."""
import os, sys, math, random, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lineage_pair as L
Numogram = L.Numogram

def table_reader(train, alpha=0.3):
    cnt = {s: collections.Counter() for s in L.STANCES}; tot = {s: collections.Counter() for s in L.STANCES}
    for s, rows in train:
        for i in range(1, len(rows)):
            key = (rows[i - 1]['X'], rows[i]['Y']); cnt[s][(key, rows[i]['X'])] += 1; tot[s][key] += 1
    def logp(s, xprev, y, x): return math.log((cnt[s][((xprev, y), x)] + alpha) / (tot[s][(xprev, y)] + 10 * alpha))
    return logp

def model_reader(kappa_hat):
    ref = Numogram.TensorBasedNumogramSystem(seed=0, dimension=3); cache = {}
    def logp(s, xprev, y, x):
        k = (s, xprev, y)
        if k not in cache:
            p, fb = ref.predict_transitions(xprev, L.field(L.cue_bias(s, y, kappa_hat)))
            if fb: p, _ = ref.predict_transitions(xprev, L.field([0.0] * 10))
            cache[k] = [float(v) for v in p.tolist()]
        return math.log(max(1e-6, cache[k][x]))
    return logp

def classify(logp, rows, upto):
    score = {s: 0.0 for s in L.STANCES}
    for i in range(1, min(len(rows), upto + 1)):
        for s in L.STANCES: score[s] += logp(s, rows[i - 1]['X'], rows[i]['Y'], rows[i]['X'])
    return max(score, key=score.get)

if __name__ == '__main__':
    kb = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0; NTR = int(sys.argv[2]) if len(sys.argv) > 2 else 1200; NTE = int(sys.argv[3]) if len(sys.argv) > 3 else 400; T = int(sys.argv[4]) if len(sys.argv) > 4 else 12; REB = (len(sys.argv) > 5 and sys.argv[5] == 'rebirth')
    rng = random.Random(77)
    def gen(n, base): return [(s, L.run_pair(base + 2 * i + 1000 * j, base + 2 * i + 1 + 1000 * j, s, T, kb, 0.35, rng, 'live', REB)) for i in range(n) for j, s in enumerate(L.STANCES)]
    train = gen(NTR, 21000000); test = gen(NTE, 47000000)
    readers = {'table (learned from labelled episodes)': table_reader(train), 'model, kappa_hat = %.2f (true)' % kb: model_reader(kb), 'model, kappa_hat = 0.35 (misspecified)': model_reader(0.35)}
    print('4-way stance accuracy, %d test episodes per stance, kappa_B = %.2f, %d steps, %s; chance 0.25' % (NTE, kb, T, 'with rebirth after a Warp entry' if REB else 'Warp absorbing'))
    print('%-42s %s' % ('reader', '  '.join('%2d steps' % u for u in (3, 6, 9, 12, 24) if u <= T)))
    for name, lp in readers.items():
        accs = []
        for upto in (3, 6, 9, 12, 24):
            if upto > T: continue
            ok = sum(classify(lp, rows, upto) == s for s, rows in test); accs.append(ok / len(test))
        print('%-42s %s' % (name, '  '.join('%7.3f' % a for a in accs)))
    # confusion at 12 steps for the model reader
    lp = readers['model, kappa_hat = %.2f (true)' % kb]; conf = collections.Counter((s, classify(lp, rows, T)) for s, rows in test)
    print('confusion (rows true, columns read), model reader, full episode:'); print('%12s %s' % ('', ' '.join('%11s' % c for c in L.STANCES)))
    for s in L.STANCES: print('%12s %s' % (s, ' '.join('%11d' % conf[(s, c)] for c in L.STANCES)))
