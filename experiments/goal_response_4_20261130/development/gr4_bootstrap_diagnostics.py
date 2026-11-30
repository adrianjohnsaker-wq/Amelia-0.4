import sys, itertools
import numpy as np
sys.path.insert(0, '.')
import hmm_mix as M
d = np.load(sys.argv[1]); ell, ys, xs, lab = d['ell'], d['ys'], d['xs'], d['lab']
sell, sys_, sxs = d['scr_ell'], d['scr_ys'], d['scr_xs']
tr, te = slice(0, 600), slice(800, 1000)
m4 = M.fit_obs(xs[tr], ys[tr], 4, 1)
t = np.array(m4['trace']); dif = np.diff(t)
print('EM trace: iters', len(t), 'first', round(t[0],3), 'last', round(t[-1],3), 'largest decrease', round(float(-dif.min()),6) if dif.min() < 0 else 0.0, 'relative', float(-dif.min()/abs(t[:-1]).max()) if dif.min()<0 else 0.0, 'at iteration', int(dif.argmin())+1 if dif.min()<0 else None)
# per-episode losses for bootstrap
mk = M.best_obs(xs[tr], ys[tr], 4, [31, 32, 33, 34]); m1 = M.best_obs(xs[tr], ys[tr], 1, [21])
mws = M.best_obs(sxs[tr], sys_[tr], 4, [31, 32, 33, 34]); m1s = M.best_obs(sxs[tr], sys_[tr], 1, [21])
live_gain = M.step_bits(M.predictive(mk['P3'], mk['pi'], ell[te], ys[te]), xs[te]) - M.step_bits(M.predictive(m1['P3'], m1['pi'], ell[te], ys[te]), xs[te])
scr_gain = M.step_bits(M.predictive(mws['P3'], mws['pi'], sell[te], sys_[te]), sxs[te]) - M.step_bits(M.predictive(m1s['P3'], m1s['pi'], sell[te], sys_[te]), sxs[te])
rng = np.random.RandomState(20261130)
def ci(v):
    n = len(v); means = np.array([v[rng.randint(0, n, n)].mean() for _ in range(20000)])
    return round(float(v.mean()), 4), (round(float(np.percentile(means, 2.5)), 4), round(float(np.percentile(means, 97.5)), 4))
print('live mixture minus single (bits a step, negative = mixture better):', ci(live_gain))
print('scrambled mixture minus single:', ci(scr_gain))
print('difference live minus scrambled:', ci(live_gain - scr_gain))
# chance for the matched accuracy: permute the true labels of the test episodes
cls, _ = M.hindsight_class(mk['P3'], mk['pi'], ell[te], ys[te]); truth = lab[te]
def best_match(c, tt):
    return max(float(np.mean([p[x] == y for x, y in zip(c, tt)])) for p in itertools.permutations(range(4)))
obs = best_match(cls, truth)
null = np.array([best_match(cls, rng.permutation(truth)) for _ in range(200)])
print('matched accuracy', round(obs,3), 'permutation null mean', round(float(null.mean()),3), '95th', round(float(np.percentile(null,95)),3))
print('ARI', round(M.adjusted_rand(cls.tolist(), truth.tolist()),3))
