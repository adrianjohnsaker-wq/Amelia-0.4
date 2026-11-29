"""Recalculate descriptive paired results using the saved session scores."""
import argparse
import json
import numpy as np
from scipy.stats import binomtest


def paired(a, b, seed):
    delta = np.asarray(a, dtype=int) - np.asarray(b, dtype=int)
    better, worse = int(np.sum(delta > 0)), int(np.sum(delta < 0))
    p = float(binomtest(better, better + worse, .5).pvalue) if better + worse else 1.0
    rng = np.random.default_rng(seed)
    draws = rng.choice(delta, size=(10000, len(delta)), replace=True).mean(axis=1)
    return {'difference': float(delta.mean()), 'paired_session_bootstrap_95_ci': list(map(float, np.quantile(draws, [.025, .975]))),
            'dynamic_only_correct': better, 'comparator_only_correct': worse, 'mcnemar_exact_p': p}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('sessions')
    p.add_argument('--out', required=True)
    a = p.parse_args()
    cases = json.load(open(a.sessions))
    result = {'dynamic_vs_short_window_matched_posthoc': paired(
        [x['matched']['dynamic']['response_correct'] for x in cases], [x['short_correct'] for x in cases], 7011),
        'dynamic_vs_active': {}}
    for i, arm in enumerate(('linguistic', 'history_transition', 'no_mesh', 'shuffled_map')):
        result['dynamic_vs_active'][arm] = paired(
            [x['active']['dynamic']['response_correct'] for x in cases],
            [x['active'][arm]['response_correct'] for x in cases], 7020 + i)
    open(a.out, 'w').write(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__': main()
