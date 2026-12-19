#!/bin/sh
# INTRON-SEL-2 confirmatory cohort.  Run only after the seal commit.  1,200 seeds, four arms each.
set -e
cd "$(dirname "$0")"
mkdir -p results
python3 regress_sel2.py
python3 run_sel2.py --first-seed 207000001 --seeds 1200 --workers 4 --output results/introsel2.json.xz
python3 regress_sel2.py
python3 replay_sel2.py results/introsel2.json.xz
python3 analyse_sel2.py results/introsel2.json.xz --out results/introsel2_analysis.json
