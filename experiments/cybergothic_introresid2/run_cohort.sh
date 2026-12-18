#!/bin/sh
# INTRON-RESID-2 confirmatory cohort.  Run only after the seal commit.  1,800 seeds, ten arms each.
set -e
cd "$(dirname "$0")"
mkdir -p results
python3 regress_resid2.py
python3 run_resid2.py --first-seed 198000001 --seeds 1800 --workers 4 --output results/introresid2.json.xz
python3 regress_resid2.py
python3 replay_resid2.py results/introresid2.json.xz
python3 analyse_resid2.py results/introresid2.json.xz --out results/introresid2_analysis.json
