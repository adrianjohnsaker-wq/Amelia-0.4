#!/bin/sh
# INTRON-SEL-1 confirmatory cohort.  Run only after the seal commit.  1,200 seeds, five arms each.
set -e
cd "$(dirname "$0")"
mkdir -p results
python3 regress_sel.py
python3 run_sel.py --first-seed 203000001 --seeds 1200 --workers 4 --output results/introsel1.json.xz
python3 regress_sel.py
python3 replay_sel.py results/introsel1.json.xz
python3 analyse_sel.py results/introsel1.json.xz --out results/introsel1_analysis.json
