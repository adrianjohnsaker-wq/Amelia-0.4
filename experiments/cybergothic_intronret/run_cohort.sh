#!/bin/sh
# INTRON-RET-1 confirmatory cohort.  Run only after the seal commit.  1,200 populations, two modes each.
set -e
cd "$(dirname "$0")"
mkdir -p results
python3 regress_ret.py
python3 ret_run.py --first-seed 209000001 --seeds 1200 --workers 4 --output results/introret1.json.xz
python3 regress_ret.py
python3 replay_ret.py results/introret1.json.xz
python3 analyse_ret.py results/introret1.json.xz --out results/introret1_analysis.json
