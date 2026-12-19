#!/bin/sh
# INTRON-RESID-6 confirmatory cohort.  Run only after the seal commit.  3,000 canonical seeds, eight arms each.
set -e
cd "$(dirname "$0")"
mkdir -p results
CG_TOPOLOGY=hybrid python3 regress_resid6.py
CG_TOPOLOGY=canonical python3 regress_resid6.py
CG_TOPOLOGY=canonical python3 run_resid6.py --first-seed 208000001 --seeds 3000 --workers 4 --output results/introresid6.json.xz
CG_TOPOLOGY=hybrid python3 regress_resid6.py
CG_TOPOLOGY=canonical python3 regress_resid6.py
CG_TOPOLOGY=canonical python3 replay_resid6.py results/introresid6.json.xz
python3 analyse_resid6.py results/introresid6.json.xz --out results/introresid6_analysis.json
