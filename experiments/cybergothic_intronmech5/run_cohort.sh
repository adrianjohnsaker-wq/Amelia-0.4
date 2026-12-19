#!/bin/sh
# INTRON-MECH-5 confirmatory cohort.  Run only after the seal commit.  1,800 seeds in each topology, three branches each.
set -e
cd "$(dirname "$0")"
mkdir -p results
for t in hybrid canonical; do
  CG_TOPOLOGY=$t python3 regress_mech5.py
  CG_TOPOLOGY=$t python3 run_mech5.py --first-seed 212000001 --seeds 1800 --workers 4 --output results/intronmech5_$t.json.xz
  CG_TOPOLOGY=$t python3 regress_mech5.py
  python3 replay_mech5.py $t results/intronmech5_$t.json.xz
done
python3 analyse_mech5.py results/intronmech5_hybrid.json.xz results/intronmech5_canonical.json.xz --out results/intronmech5_analysis.json
