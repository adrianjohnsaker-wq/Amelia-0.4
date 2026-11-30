#!/usr/bin/env python3
"""MOTOR-1 reporting decomposition. This is not a registered claim: the registered verdicts are in result/RESULT.txt.

Means over the registered seeds, for each regime, and paired effects with a 5,000-draw bootstrap over seeds (random seed 7).
Reads result/runs.tar.xz, extracts it to a temporary directory, and writes result/DECOMPOSITION.txt.

Usage: python3 report_decomposition.py <result dir>
"""
import glob
import json
import os
import random
import statistics as st
import sys
import tarfile
import tempfile

res = sys.argv[1]
with tempfile.TemporaryDirectory() as tmp:
    with tarfile.open(os.path.join(res, 'runs.tar.xz'), 'r:xz') as archive:
        archive.extractall(tmp)
    runs = {}
    for path in glob.glob(os.path.join(tmp, 'runs', '*_on.json')):
        m = json.load(open(path))['measures']
        runs[(m['regime'], m['seed'])] = m

seeds = sorted({s for (_, s) in runs})
REG = ['B', 'DT', 'DTID', 'MOTOR', 'MOTORW']
carry = lambda m: ((m['silence']['before']['plus'] - m['silence']['before']['minus'])
                   + (m['silence']['late']['minus'] - m['silence']['late']['plus'])) / 2
FIELDS = {'coupling': lambda m: m['coupling']['late'], 'carry': carry,
          'persistence': lambda m: m['refrain']['persistence'], 'territories': lambda m: m['refrain']['territoriesEnd']}

rng = random.Random(7)


def paired(a, b, f):
    d = [f(runs[(a, s)]) - f(runs[(b, s)]) for s in seeds if (a, s) in runs and (b, s) in runs]
    bs = sorted(st.mean([rng.choice(d) for _ in d]) for _ in range(5000))
    return f'{st.mean(d):+.3f} [{bs[125]:+.3f}, {bs[4875]:+.3f}]'


out = [f'seeds with all five regimes: {sum(all((r, s) in runs for r in REG) for s in seeds)}', '']
for name, f in FIELDS.items():
    out.append(f'{name:12s} ' + ' | '.join(
        f"{r} {st.mean([f(runs[(r, s)]) for s in seeds if (r, s) in runs]):.3f}" for r in REG))
out += ['',
        'record effect, coupling (DTID - DT):          ' + paired('DTID', 'DT', FIELDS['coupling']),
        'refrain effect, coupling (MOTOR - DTID):     ' + paired('MOTOR', 'DTID', FIELDS['coupling']),
        'refrain effect, carry (MOTOR - DTID):        ' + paired('MOTOR', 'DTID', FIELDS['carry']),
        'refrain effect, persistence (MOTOR - DTID):  ' + paired('MOTOR', 'DTID', FIELDS['persistence'])]
text = '\n'.join(out) + '\n'
print(text, end='')
open(os.path.join(res, 'DECOMPOSITION.txt'), 'w').write(text)
