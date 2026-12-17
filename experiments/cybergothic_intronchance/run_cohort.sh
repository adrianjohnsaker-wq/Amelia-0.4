#!/bin/sh
# INTRON-CHANCE-1 confirmatory cohort.  Run only after the seal commit.  240 populations, four parser modes each.
set -e
cd "$(dirname "$0")"
python3 regress_chance.py
python3 chance_run.py --first-seed 189000001 --seeds 240 --workers 4 --output results/intronchance1.json.xz
python3 regress_chance.py
python3 analyse_chance.py results/intronchance1.json.xz --out results/intronchance1_analysis.json
