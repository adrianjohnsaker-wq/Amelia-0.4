#!/bin/sh
# INTRON-MECH-2 confirmatory cohort.  Run only after the seal commit.  600 seeds per topology, four branches each.
set -e
cd "$(dirname "$0")"
mkdir -p results
for t in hybrid canonical; do
  CG_TOPOLOGY=$t python3 regress_mech_r7.py
  CG_TOPOLOGY=$t python3 run_mech_r7.py --first-seed 193000001 --seeds 600 --workers 4 --output results/intronmech2_$t.json.xz
  python3 replay_mech_r7.py $t results/intronmech2_$t.json.xz
done
python3 analyse_mech_r7.py results/intronmech2_hybrid.json.xz results/intronmech2_canonical.json.xz --out results/intronmech2_analysis.json
