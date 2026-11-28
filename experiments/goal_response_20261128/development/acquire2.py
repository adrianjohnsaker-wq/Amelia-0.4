"""DEVELOPMENT ONLY (unregistered): rung R1 again, with a structured learner. The reader entertains the 24 permutation codes as hypotheses
and, inside an episode, the 4 goals: 96 joint hypotheses scored by the field-derived word posteriors. Revealed goals update the code posterior."""
import sys, math, random, itertools
sys.argv = [sys.argv[0]]
import acquire as A
S = A.S; R = A.R
PERMS = list(itertools.permutations(range(4)))

def stream(ep, q, logprior):
    """Predict each word before it arrives from the joint (code, goal) posterior; return log-loss per step."""
    res = []; lj = {}
    for pi, perm in enumerate(PERMS):
        for g in range(4): lj[(pi, g)] = logprior[pi] - math.log(4)
    for t in range(8):
        c = ep['challenges'][t]
        m = max(lj.values()); z = sum(math.exp(v - m) for v in lj.values())
        pw = [0.0] * 4
        for (pi, g), v in lj.items(): pw[PERMS[pi][(g + c) % 4]] += math.exp(v - m) / z
        pw = [(1 - 1e-3) * x + 1e-3 / 4 for x in pw]; w = ep['word_idx'][t]
        res.append(-math.log2(pw[w]))
        for (pi, g) in lj: lj[(pi, g)] += math.log(max(1e-12, q[t][PERMS[pi][(g + c) % 4]]))
    return res

def reveal(ep, q, logprior):
    new = list(logprior)
    for pi, perm in enumerate(PERMS):
        for t in range(8): new[pi] += math.log(max(1e-12, q[t][perm[(ep['goal'] + ep['challenges'][t]) % 4]]))
    m = max(new); z = math.log(sum(math.exp(v - m) for v in new)) + m
    return [v - z for v in new]

if __name__ == '__main__':
    cal = R.calibrate(); rng = random.Random(9090)
    tau_w = 0.0002; RUNS, EPS = 12, 48
    curve = [[] for _ in range(EPS)]; direct = [[] for _ in range(EPS)]; known = [[] for _ in range(EPS)]; correct_by = [[] for _ in range(EPS)]
    for run in range(RUNS):
        pidx = rng.randrange(24); perm = PERMS[pidx]; lp = [-math.log(24)] * 24; lpd = [-math.log(24)] * 24
        for i in range(EPS):
            ep = A.episode_perm(83000000 + run * 100003 + i * 7919, rng.randrange(4), perm, rng)
            q = A.word_posteriors(cal, ep['events'], tau_w)
            qd = [[1.0 if w == ep['word_idx'][t] else 0.0 for w in range(4)] for t in range(8)]
            curve[i].append(sum(stream(ep, q, lp)[1:]) / 7); direct[i].append(sum(stream(ep, qd, lpd)[1:]) / 7)
            kn = [-math.log(1e-9)] * 24; kn = [-30.0] * 24; kn[pidx] = 0.0                      # the code known in advance (pilot's condition)
            known[i].append(sum(stream(ep, q, kn)[1:]) / 7)
            correct_by[i].append(int(max(range(24), key=lambda j: lp[j]) == pidx))
            lp = reveal(ep, q, lp); lpd = reveal(ep, qd, lpd)
    print('structured learner, hidden code, %d runs x %d episodes; bits/step over steps 2-8' % (RUNS, EPS))
    print('episodes   field reader   symbol reader   code known in advance   share of runs whose leading code is right (before the episode)')
    for a, b in ((1, 1), (2, 2), (3, 3), (4, 6), (7, 12), (13, 24), (25, 48)):
        f = lambda c: sum(sum(c[i]) / RUNS for i in range(a - 1, b)) / (b - a + 1)
        print('%3d-%-3d     %.3f          %.3f           %.3f                   %.2f' % (a, b, f(curve), f(direct), f(known), f(correct_by)))
