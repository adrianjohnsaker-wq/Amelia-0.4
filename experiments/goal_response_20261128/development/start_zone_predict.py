"""DEVELOPMENT ONLY: the soft next-response reader (taught code) when the Numogram starts in the Time-Circuit instead of the Warp: does the field/path dissociation survive?"""
import sys, math, random
sys.argv = [sys.argv[0]]
import seq_predict as S
import start_zone as Z
R = S.R

if __name__ == '__main__':
    cal = R.calibrate()
    for start in (3, 1, 7):
        rng = random.Random(1000 + start)
        mk = lambda n, base: [Z.episode_from(base + i * 7919, rng.randrange(4), rng, start) for i in range(n)]
        dev = mk(40, 31000000); test = mk(80, 52000000)
        for ep in dev + test: ep['cs'] = S.costs(cal, ep['events'])
        best = None
        for tau in (0.0002, 0.0005, 0.001, 0.002, 0.004, 0.008, 0.016, 0.03):
            m = sum(sum(x[0] for x in S.score_stream(ep, ep['cs'], tau, 0.0)[1:]) for ep in dev) / (len(dev) * 7)
            if best is None or m < best[0]: best = (m, tau)
        tau = best[1]
        def mean(fn): return sum(sum(x[0] for x in fn(ep)[1:]) / 7 for ep in test) / len(test)
        field = mean(lambda e: S.score_stream(e, e['cs'], tau, 0.0)); gates = mean(lambda e: S.score_stream(e, [([0] * 4, b) for a, b in e['cs']], tau, 1.0))
        hard = mean(lambda e: S.hard_stream(e, e['cs'])); habit = mean(lambda e: S.habit_streams(e)[1]); direct = mean(S.direct_stream)
        acc2 = sum(S.score_stream(e, e['cs'], tau, 0.0)[1][1] for e in test) / len(test)
        print('start zone %d (tau %.4g): bits/step over steps 2-8: field %.3f | sampled gates only %.3f | pilot decoder (hard) %.3f | habit (same challenge) %.3f | direct symbols %.3f | step-2 accuracy of the field reader %.2f' % (start, tau, field, gates, hard, habit, direct, acc2))
