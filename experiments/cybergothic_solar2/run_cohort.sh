#!/bin/sh
# SOLAR-2 confirmatory cohort.  Run only after the seal commit.
# Block A (primary): 5 arms x 11 S x 96 seeds = 5,280 worlds, g = 0.15, native feedback gain 1.35.
# Block B (exploratory, no claims): closed and open at feedback gain 1.0, 1.8, 2.5 and at clock gain g = 0, 0.5, 1.5, 4 (native feedback gain),
#   S in {1.0, 1.4, 2.0, 3.0}, 48 seeds: 2 arms x 7 settings x 4 S x 48 seeds = 2,688 worlds.
set -e
cd "$(dirname "$0")"
mkdir -p results
python3 regress2.py
python3 confirm2.py --arms canonical,closed,open,placebo_outside,placebo_entrance --S 0.8,0.9,1.0,1.1,1.2,1.3,1.4,1.5,1.6,2.0,3.0 \
    --first-seed 194000001 --seeds 96 --cap 1500 --workers 4 --output results/solar2_blockA.json.xz
python3 replay2.py results/solar2_blockA.json.xz
python3 analyse2.py results/solar2_blockA.json.xz --out results/solar2_analysis.json
for fg in 1.0 1.8 2.5; do
  python3 confirm2.py --arms closed,open --S 1.0,1.4,2.0,3.0 --first-seed 194100001 --seeds 48 --feedback-gain $fg --workers 4 --output results/solar2_blockB_fg$fg.json.xz
done
for g in 0 0.5 1.5 4; do
  python3 confirm2.py --arms closed,open --S 1.0,1.4,2.0,3.0 --first-seed 194100001 --seeds 48 --g $g --workers 4 --output results/solar2_blockB_g$g.json.xz
done
python3 regress2.py
