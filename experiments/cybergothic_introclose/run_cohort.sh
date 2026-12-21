#!/bin/sh
# INTRON-CLOSE-1 confirmatory cohort.  Run only after the seal commit.  3,000 seeds in each topology, ten arms each.
set -e
cd "$(dirname "$0")"
mkdir -p results
for t in hybrid canonical; do
  CG_TOPOLOGY=$t python3 regress_close.py
  CG_TOPOLOGY=$t python3 run_close.py --first-seed 214000001 --seeds 3000 --workers 4 --output results/introclose_$t.json.xz
  CG_TOPOLOGY=$t python3 regress_close.py
  CG_TOPOLOGY=$t python3 replay_close.py results/introclose_$t.json.xz
done
python3 analyse_close.py results/introclose_hybrid.json.xz results/introclose_canonical.json.xz --out results/introclose_analysis.json
