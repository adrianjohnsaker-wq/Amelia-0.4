#!/bin/sh
# WIRE-1 confirmatory cohort.  Run only after the seal commit.
# 4 arms x 11 S x 192 seeds = 8,448 worlds, g = 0.15, native feedback gain; about 3 s each, about 1.8 h on four workers.
set -e
cd "$(dirname "$0")"
mkdir -p results
python3 regress_wire.py
python3 run_wire.py --arms canonical,closed,syz_kept,syz_broken --S 0.8,0.9,1.0,1.1,1.2,1.3,1.4,1.5,1.6,2.0,3.0 \
    --first-seed 197000001 --seeds 192 --cap 1500 --workers 4 --output results/wire1.json.xz
python3 replay_wire.py results/wire1.json.xz
python3 analyse_wire.py results/wire1.json.xz --out results/wire1_analysis.json
python3 regress_wire.py
