#!/bin/sh
# BASE-1 confirmatory cohort.  Run only after the seal commit.  1,000 seeds in each topology, three arms each.
set -e
cd "$(dirname "$0")"
mkdir -p results
for t in hybrid canonical; do
  CG_TOPOLOGY=$t python3 regress_bm.py
  CG_TOPOLOGY=$t python3 run_bm.py --first-seed 215000001 --seeds 1000 --workers 4 --output results/base1_$t.json.xz
  CG_TOPOLOGY=$t python3 regress_bm.py
  CG_TOPOLOGY=$t python3 replay_bm.py results/base1_$t.json.xz
  python3 analyse_bm.py results/base1_$t.json.xz --label base-1-v1-$t --out results/base1_${t}_analysis.json
done
