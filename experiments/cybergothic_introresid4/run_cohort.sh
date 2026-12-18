#!/bin/sh
# INTRON-RESID-4 confirmatory cohort.  Run only after the seal commit.  1,800 seeds, five arms each.
set -e
cd "$(dirname "$0")"
mkdir -p results
python3 regress_resid4.py
python3 run_resid4.py --first-seed 200000001 --seeds 1800 --workers 4 --output results/introresid4.json.xz
python3 regress_resid4.py
python3 replay_resid4.py results/introresid4.json.xz
python3 analyse_resid4.py results/introresid4.json.xz --out results/introresid4_analysis.json
