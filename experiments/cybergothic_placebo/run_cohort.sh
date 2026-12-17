#!/bin/sh
# PLACEBO-1 confirmatory cohort.  Run only after the seal commit.  1,728 worlds (2 arms x 9 S x 96 seeds).
set -e
cd "$(dirname "$0")"
python3 regress_placebo.py
python3 placebo_run.py --arms placebo_outside,placebo_entrance --S 0.8,0.9,1.0,1.1,1.2,1.3,1.4,1.5,1.6 \
    --first-seed 186000001 --seeds 96 --cap 1500 --workers 4 --output results/placebo1_cap1500.json.xz
python3 regress_placebo.py
python3 replay_placebo.py results/placebo1_cap1500.json.xz
python3 analyse_placebo.py ../cybergothic_solar/results/solar1_cap1500.json.xz results/placebo1_cap1500.json.xz --out results/placebo1_analysis.json
