#!/bin/sh
# INTRON-POP-1 confirmatory cohort.  Run only after the seal commit.  1,000 seeds in each topology, thirteen arms each.
set -e
cd "$(dirname "$0")"
mkdir -p results
for t in hybrid canonical; do
  CG_TOPOLOGY=$t python3 regress_pop1.py
  CG_TOPOLOGY=$t python3 run_pop1.py --first-seed 214000001 --seeds 1000 --workers 4 --output results/intropop1_$t.json.xz
  CG_TOPOLOGY=$t python3 regress_pop1.py
  CG_TOPOLOGY=$t python3 replay_pop1.py results/intropop1_$t.json.xz
  python3 analyse_pop1.py results/intropop1_$t.json.xz --label intron-pop-1-v1-$t --out results/intropop1_${t}_analysis.json
done
