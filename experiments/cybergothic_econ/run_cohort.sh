#!/bin/sh
# ECON-RET confirmatory cohort.  Run only after the seal commit.  1,000 seeds in each topology, eleven arms each.
set -e
cd "$(dirname "$0")"
mkdir -p results
for t in hybrid canonical; do
  CG_TOPOLOGY=$t python3 regress_ec.py
  CG_TOPOLOGY=$t python3 run_ec.py --first-seed 219000001 --seeds 1000 --workers 4 --output results/econ_$t.json.xz
  CG_TOPOLOGY=$t python3 regress_ec.py
  CG_TOPOLOGY=$t python3 replay_ec.py results/econ_$t.json.xz
  python3 analyse_ec.py results/econ_$t.json.xz --label econ-ret-v1-$t --out results/econ_${t}_analysis.json
done
