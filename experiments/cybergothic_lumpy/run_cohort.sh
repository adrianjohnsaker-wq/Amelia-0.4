#!/bin/sh
# BASE-4 confirmatory cohort.  Run only after the seal commit.  1,000 seeds in each topology, eight arms each.
set -e
cd "$(dirname "$0")"
mkdir -p results
for t in hybrid canonical; do
  CG_TOPOLOGY=$t python3 regress_lm.py
  CG_TOPOLOGY=$t python3 run_lm.py --first-seed 218000001 --seeds 1000 --workers 4 --output results/base4_$t.json.xz
  CG_TOPOLOGY=$t python3 regress_lm.py
  CG_TOPOLOGY=$t python3 replay_lm.py results/base4_$t.json.xz
  python3 analyse_lm.py results/base4_$t.json.xz --label base-4-v1-$t --out results/base4_${t}_analysis.json
done
