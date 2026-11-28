"""DEVELOPMENT ONLY: what size of difference in next-response log-loss (bits/step, steps 2-8) would 12 or 48 episodes see?"""
import sys, random, statistics as st
sys.argv = [sys.argv[0]]
import seq_predict as S
R = S.R
if __name__ == '__main__':
    cal = R.calibrate(); rng = random.Random(777); tau = 0.0005
    eps = [S.episode(52000000 + i * 7919, rng.randrange(4), rng) for i in range(200)]
    for i, ep in enumerate(eps):
        ep['cs'] = S.costs(cal, ep['events']); d = eps[(i + 1) % len(eps)]
        ne, _ = R.replay(ep['seed'], ep['challenges'], [R.NEUTRAL] * 8); ye, _ = R.replay(ep['seed'], ep['challenges'], d['words'])
        ep['cs_neutral'] = S.costs(cal, ne); ep['cs_yoked'] = S.costs(cal, ye)
    def per_ep(fn): return [sum(x[0] for x in fn(ep)[1:]) / 7 for ep in eps]
    P = {'soft': per_ep(lambda e: S.score_stream(e, e['cs'], tau, 0.0)), 'hard': per_ep(lambda e: S.hard_stream(e, e['cs'])),
         'habit': per_ep(lambda e: S.habit_streams(e)[1]), 'yoked': per_ep(lambda e: S.score_stream(e, e['cs_yoked'], tau, 0.0)),
         'neutral': per_ep(lambda e: S.score_stream(e, e['cs_neutral'], tau, 0.0)), 'gates': per_ep(lambda e: S.score_stream(e, [([0]*4, b) for a, b in e['cs']], tau, 1.0))}
    print('200 development episodes: mean bits/step (steps 2-8) and between-episode sd')
    for k, v in P.items(): print('  %-8s mean %.3f sd %.3f' % (k, st.mean(v), st.pstdev(v)))
    def halfwidth(a, b, n, reps=4000):
        r = random.Random(11); diffs = []
        idx = list(range(len(a)))
        for _ in range(reps):
            s = [r.choice(idx) for _ in range(n)]; diffs.append(sum(a[i] - b[i] for i in s) / n)
        diffs.sort(); return (diffs[int(.975 * reps)] - diffs[int(.025 * reps)]) / 2, st.mean(diffs)
    print('contrast (first minus second), mean over all 200, and 95%% half-width of the mean at n=12 and n=48 episodes')
    for a, b in (('soft', 'hard'), ('soft', 'habit'), ('soft', 'yoked'), ('soft', 'neutral'), ('soft', 'gates'), ('hard', 'habit')):
        h12, m = halfwidth(P[a], P[b], 12); h48, _ = halfwidth(P[a], P[b], 48)
        print('  %-6s - %-8s %+.3f   half-width n=12: %.3f   n=48: %.3f' % (a, b, m, h12, h48))
