#!/bin/sh
# BASE-3 confirmatory cohort.  Run only after the seal commit.  1,000 seeds in each topology, seven arms each.
set -e
cd "$(dirname "$0")"
mkdir -p results
for t in hybrid canonical; do
  CG_TOPOLOGY=$t python3 regress_ds.py
  CG_TOPOLOGY=$t python3 run_ds.py --first-seed 217000001 --seeds 1000 --workers 4 --output results/base3_$t.json.xz
  CG_TOPOLOGY=$t python3 regress_ds.py
  CG_TOPOLOGY=$t python3 replay_ds.py results/base3_$t.json.xz
  python3 analyse_ds.py results/base3_$t.json.xz --label base-3-v1-$t --out results/base3_${t}_analysis.json
done
