#!/bin/sh
# INTRON-RESID-3 confirmatory cohort.  Run only after the seal commit.  2,400 seeds, twenty-two arms each (about 1.5 h on four workers).
set -e
cd "$(dirname "$0")"
mkdir -p results
python3 regress_resid3.py
python3 run_resid3.py --first-seed 199000001 --seeds 2400 --workers 4 --output results/introresid3.json.xz
python3 regress_resid3.py
python3 replay_resid3.py results/introresid3.json.xz
python3 analyse_resid3.py results/introresid3.json.xz --out results/introresid3_analysis.json
