#!/bin/sh
# INTRON-RESID-7 confirmatory cohort.  Run only after the seal commit.  3,600 canonical-topology seeds, six arms each (the 09->90 arm only where the edit opens the transferred digits).
set -e
cd "$(dirname "$0")"
mkdir -p results
CG_TOPOLOGY=hybrid python3 regress_resid7.py
CG_TOPOLOGY=canonical python3 regress_resid7.py
CG_TOPOLOGY=canonical python3 run_resid7.py --first-seed 211000001 --seeds 3600 --workers 4 --output results/introresid7.json.xz
CG_TOPOLOGY=hybrid python3 regress_resid7.py
CG_TOPOLOGY=canonical python3 regress_resid7.py
CG_TOPOLOGY=canonical python3 replay_resid7.py results/introresid7.json.xz
python3 analyse_resid7.py results/introresid7.json.xz --out results/introresid7_analysis.json
