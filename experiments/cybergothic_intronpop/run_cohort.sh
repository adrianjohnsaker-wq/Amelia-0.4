#!/bin/sh
# INTRON-POP-1 confirmatory cohort.  Run only after the seal commit.  1,000 seeds, thirteen arms each.
set -e
cd "$(dirname "$0")"
mkdir -p results
python3 regress_pop1.py
python3 run_pop1.py --first-seed 214000001 --seeds 1000 --workers 4 --output results/intropop1.json.xz
python3 regress_pop1.py
python3 replay_pop1.py results/intropop1.json.xz
python3 analyse_pop1.py results/intropop1.json.xz --out results/intropop1_analysis.json
