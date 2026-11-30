#!/usr/bin/env python3
"""INSCRIPTION-3 power at the state level (Amendment 4), computed before any pilot result is read.

Planning values come from INSCRIPTION-2's registered output (source/inscription2-RESULT.json). Its twelve copies are six states,
two streams each: copies 2k-1 and 2k share a start record. Each state's contrast is the mean of its two copies. H2 and H3 use
INSCRIPTION-2's C2 and C3. H4 (order, D minus T) has no prior, so its planning SD is C3's, the largest observed (conservative).

Detectable effect at 80% power, one-sided, paired by state: d = (z_alpha + z_beta) * SD / sqrt(n).
Alpha 0.0167 is the first Holm step across three claims (0.05/3), the most stringent. 0.025 is the second step.
"""
import json
import math
from statistics import NormalDist, mean, stdev

N = NormalDist()
Z_BETA = N.inv_cdf(0.80)
data = json.load(open('experiments/inscription3/source/inscription2-RESULT.json'))
claims = {c['name']: c for c in data['claims']}

def states(name):
    x = claims[name]['perCopy']
    return [(x[2 * k] + x[2 * k + 1]) / 2 for k in range(len(x) // 2)]

print('INSCRIPTION-2 state-level contrasts (six states):')
planning = {}
for name in ('C2', 'C3'):
    s = states(name)
    planning[name] = (mean(s), stdev(s))
    print(f'  {name}: states {[round(v, 1) for v in s]}; mean {mean(s):.2f}; sd {stdev(s):.2f}')
sd_h4 = planning['C3'][1]
planning_sd = {'H2': planning['C2'][1], 'H3': planning['C3'][1], 'H4': sd_h4}
print(f'  H4 planning sd (no prior; C3 proxy): {sd_h4:.2f}')

print('\nDetectable effect (steps) at 80% power, paired by state:')
print('  n_states  copies  alpha   H2      H3      H4')
for n in (12, 18, 24):
    for alpha in (0.0167, 0.025):
        z = N.inv_cdf(1 - alpha)
        vals = {h: (z + Z_BETA) * planning_sd[h] / math.sqrt(n) for h in ('H2', 'H3', 'H4')}
        print(f"  {n:8d}  {2 * n:6d}  {alpha:<6}  {vals['H2']:6.1f}  {vals['H3']:6.1f}  {vals['H4']:6.1f}")

print('\nExact sign-flip over states: 2^18 = %d patterns for 18 states; minimum one-sided p = %.1e.' % (2 ** 18, 2 ** -18))
print('For comparison, the six INSCRIPTION-2 states give a minimum p of 1/64 = %.4f.' % (1 / 64))
