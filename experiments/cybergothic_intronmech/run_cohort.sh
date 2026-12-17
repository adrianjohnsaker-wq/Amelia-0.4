#!/bin/sh
# INTRON-MECH-1 confirmatory cohort.  Run only after the seal commit.  600 seeds, six arms each.
set -e
cd "$(dirname "$0")"
python3 regress_mech.py
python3 run_mech.py --first-seed 188000001 --seeds 600 --workers 4 --output results/intronmech1.json.xz
python3 regress_mech.py
python3 replay_mech.py results/intronmech1.json.xz
python3 analyse_mech.py results/intronmech1.json.xz --out results/intronmech1_analysis.json
