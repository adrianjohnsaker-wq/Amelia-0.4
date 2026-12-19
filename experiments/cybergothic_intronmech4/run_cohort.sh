#!/bin/sh
# INTRON-MECH-4 confirmatory cohort.  Run only after the seal commit.  1,500 seeds hybrid, 1,800 canonical, four branches each.
set -e
cd "$(dirname "$0")"
mkdir -p results
for t in hybrid canonical; do
  N=1500; [ $t = canonical ] && N=1800
  CG_TOPOLOGY=$t python3 regress_mech4.py
  CG_TOPOLOGY=$t python3 run_mech4.py --first-seed 210000001 --seeds $N --workers 4 --output results/intronmech4_$t.json.xz
  CG_TOPOLOGY=$t python3 regress_mech4.py
  python3 replay_mech4.py $t results/intronmech4_$t.json.xz
done
python3 analyse_mech4.py results/intronmech4_hybrid.json.xz results/intronmech4_canonical.json.xz --out results/intronmech4_analysis.json
