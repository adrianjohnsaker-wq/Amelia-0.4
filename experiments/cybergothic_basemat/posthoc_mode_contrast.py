"""POST HOC, UNREGISTERED: canonical minus hybrid for the BASE-1 return-cut effect, from the stored BASE-1 results (same seed numbers, 1,000 seeds per mode; seeds are the resampling unit).
Outcomes at 240 units: extinct (living == 0) under cut; entropy and living hosts as (cut - natural).  Label base-1-posthoc-mode-v1, 20,000 resamples, 95% percentile intervals."""
import json, lzma, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar'))
from analyse import rng_for
R = {t: {r['seed']: r for r in json.loads(lzma.decompress(open(os.path.join(HERE, 'results', f'base1_{t}.json.xz'), 'rb').read()))} for t in ('hybrid', 'canonical')}
seeds = sorted(R['hybrid']); assert seeds == sorted(R['canonical'])
g = lambda t, a, k: np.array([R[t][s]['arms'][a]['240'][k] for s in seeds], float)
ext = lambda t: (g(t, 'cut', 'living') == 0).astype(float)
v = {'extinct_cut_canonical_minus_hybrid': ext('canonical') - ext('hybrid'),
     'entropy_effect_canonical_minus_hybrid': (g('canonical', 'cut', 'entropy') - g('canonical', 'natural', 'entropy')) - (g('hybrid', 'cut', 'entropy') - g('hybrid', 'natural', 'entropy')),
     'living_effect_canonical_minus_hybrid': (g('canonical', 'cut', 'living') - g('canonical', 'natural', 'living')) - (g('hybrid', 'cut', 'living') - g('hybrid', 'natural', 'living'))}
rng = rng_for('base-1-posthoc-mode-v1'); n = len(seeds); idx = [rng.integers(0, n, n) for _ in range(20000)]
out = {}
for k, x in v.items():
    d = np.array([x[i].mean() for i in idx]); out[k] = {'estimate': float(x.mean()), 'ci': [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))]}
open(os.path.join(HERE, 'results', 'base1_posthoc_mode_contrast.json'), 'w').write(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
