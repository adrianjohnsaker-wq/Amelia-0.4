#!/bin/sh
# GAIN-1 confirmatory cohort.  Run only after the seal commit.  9,984 worlds (4 g x 2 arms x 13 S x 96 seeds), about 1.5 hours on four workers.
set -e
cd "$(dirname "$0")"
python3 regress_gain.py
python3 gain_run.py --arms closed,open --g 0.0,0.5,1.5,4.0 --S 0.8,0.9,1.0,1.1,1.2,1.3,1.4,1.5,1.6,1.7,1.8,1.9,2.0 \
    --first-seed 186000001 --seeds 96 --cap 1500 --workers 4 --output results/gain1_cap1500.json.xz
python3 regress_gain.py
python3 replay_gain.py results/gain1_cap1500.json.xz
python3 analyse_gain.py ../cybergothic_solar/results/solar1_cap1500.json.xz results/gain1_cap1500.json.xz --out results/gain1_analysis.json
