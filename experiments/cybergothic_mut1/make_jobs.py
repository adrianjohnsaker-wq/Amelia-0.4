"""Job list for MUT-1: every cell below on every seed.  python3 make_jobs.py FIRST_SEED N_SEEDS OUT.json"""
import json, sys

CLOSED_ARMS = ('canonical', 'closed')
S_CLOSED = (1.0, 1.1, 1.2, 1.3, 1.4, 1.6, 2.0)
S_OPEN = (1.0, 1.3, 1.6)
K_GRID = (0.0, 0.1, 0.3, 1.0, 3.0)
# volume-matched constant-mutation controls: (arm, S) -> {K: c}, c frozen from development seeds (see REGISTRATION.md)
MATCHED = {('canonical', 1.2): {0.3: 0.24, 1.0: 0.49, 3.0: 0.85},
           ('open', 1.0): {0.3: 0.07, 1.0: 0.20, 3.0: 0.46}}


def cells():
    grid = [(a, S) for a in CLOSED_ARMS for S in S_CLOSED] + [('open', S) for S in S_OPEN]
    out = []
    for arm, S in grid:
        out.append((arm, S, 1.0, 0.0))                      # native reference (base = 1, K = 0)
        for K in K_GRID:
            out.append((arm, S, 0.0, K))                    # surplus-driven mutation (base = 0)
    for (arm, S), m in MATCHED.items():
        for K, c in m.items():
            out.append((arm, S, c, 0.0))                    # volume-matched constant rate (base = c, K = 0)
    return out


if __name__ == '__main__':
    first, n, path = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    jobs = [[arm, S, base, K, seed] for (arm, S, base, K) in cells() for seed in range(first, first + n)]
    json.dump(jobs, open(path, 'w'))
    print(len(cells()), 'cells', len(jobs), 'worlds')
