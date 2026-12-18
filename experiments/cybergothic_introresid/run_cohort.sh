#!/bin/sh
# INTRON-RESID-1 confirmatory cohort.  Run only after the seal commit.  900 seeds, fourteen arms each.
set -e
cd "$(dirname "$0")"
mkdir -p results
python3 regress_resid.py
python3 run_resid.py --first-seed 195000001 --seeds 900 --workers 4 --output results/introresid1.json.xz
python3 regress_resid.py
python3 replay_resid.py results/introresid1.json.xz
python3 analyse_resid.py results/introresid1.json.xz --out results/introresid1_analysis.json
