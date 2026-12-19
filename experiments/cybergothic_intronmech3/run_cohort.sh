#!/bin/sh
# INTRON-MECH-3 confirmatory cohort.  Run only after the seal commit.  1,500 seeds hybrid, 1,800 canonical, six branches each.
set -e
cd "$(dirname "$0")"
mkdir -p results
for t in hybrid canonical; do
  N=1500; [ $t = canonical ] && N=1800
  CG_TOPOLOGY=$t python3 regress_mech3.py
  CG_TOPOLOGY=$t python3 run_mech3.py --first-seed 194000001 --seeds $N --workers 4 --output results/intronmech3_$t.json.xz
  CG_TOPOLOGY=$t python3 regress_mech3.py
  python3 replay_mech3.py $t results/intronmech3_$t.json.xz
done
python3 analyse_mech3.py results/intronmech3_hybrid.json.xz results/intronmech3_canonical.json.xz --out results/intronmech3_analysis.json
