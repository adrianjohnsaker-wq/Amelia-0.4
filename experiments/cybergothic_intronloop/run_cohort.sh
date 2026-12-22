#!/bin/sh
# INTRON-LOOP-1 confirmatory cohort.  Run only after the seal commit.  1,000 seeds in each topology.  Pass hybrid or canonical to run one topology.
set -e
cd "$(dirname "$0")"
mkdir -p results
for t in ${1:-hybrid canonical}; do
  CG_TOPOLOGY=$t python3 regress_loop.py
  CG_TOPOLOGY=$t python3 run_loop.py --first-seed 216000001 --seeds 1000 --extra 200 --output results/intronloop1_$t.json.xz
  CG_TOPOLOGY=$t python3 regress_loop.py
  CG_TOPOLOGY=$t python3 replay_loop.py results/intronloop1_$t.json.xz
  python3 analyse_loop.py results/intronloop1_$t.json.xz --label intron-loop-1-v1-$t --out results/intronloop1_${t}_analysis.json
done
