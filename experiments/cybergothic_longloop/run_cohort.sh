#!/bin/sh
# LOOP-1 confirmatory cohort.  Run only after the registration is sealed.  The regression gate must pass first.
set -e
cd "$(dirname "$0")"
mkdir -p results
python3 regress_loop.py                      # hard gate
python3 loop1_run.py --first-seed 188000001 --seeds 96 --output results/loop1_cohort.json.xz
python3 regress_loop.py > results/regress_after.txt
python3 analyse_loop1.py results/loop1_cohort.json.xz --out results/analysis.json --label loop1-v1 > results/analysis_stdout.txt
python3 replay_loop1.py results/loop1_cohort.json.xz | tee results/replay_audit.txt
