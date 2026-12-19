#!/bin/sh
# INTRON-RESID-5 confirmatory cohort.  Run only after the seal commit.  3,600 seeds, six arms each (the 09->90 arm only where the edit opens the transferred digits).
set -e
cd "$(dirname "$0")"
mkdir -p results
python3 regress_resid5.py
python3 run_resid5.py --first-seed 201000001 --seeds 3600 --workers 4 --output results/introresid5.json.xz
python3 regress_resid5.py
python3 replay_resid5.py results/introresid5.json.xz
python3 analyse_resid5.py results/introresid5.json.xz --out results/introresid5_analysis.json
