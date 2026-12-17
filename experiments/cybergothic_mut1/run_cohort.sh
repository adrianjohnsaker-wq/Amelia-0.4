#!/bin/sh
# MUT-1 confirmatory cohort.  Run only after the registration is sealed.  The regression gate must pass first.
set -e
cd "$(dirname "$0")"
python3 regress_mut1.py                     # hard gate: base = 1, K = 0 reproduces the archived engine on seeds 1-3
python3 make_jobs.py 187000001 128 results/jobs.json
python3 mut1_run.py --jobs results/jobs.json --output results/mut1_cohort.json.xz
python3 regress_mut1.py > results/regress_after.txt
python3 analyse_mut1.py results/mut1_cohort.json.xz --out results/analysis.json --label mut1-v1 > results/analysis_stdout.txt
python3 replay_mut1.py results/mut1_cohort.json.xz | tee results/replay_audit.txt
