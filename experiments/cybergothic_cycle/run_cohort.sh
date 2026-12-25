#!/bin/sh
# BASE-2 confirmatory cohort.  Run only after the seal commit.  1,000 seeds in each topology, six arms each.
set -e
cd "$(dirname "$0")"
mkdir -p results
for t in hybrid canonical; do
  CG_TOPOLOGY=$t python3 regress_cy.py
  CG_TOPOLOGY=$t python3 run_cy.py --first-seed 216000001 --seeds 1000 --workers 4 --output results/base2_$t.json.xz
  CG_TOPOLOGY=$t python3 regress_cy.py
  CG_TOPOLOGY=$t python3 replay_cy.py results/base2_$t.json.xz
  python3 analyse_cy.py results/base2_$t.json.xz --label base-2-v1-$t --out results/base2_${t}_analysis.json
done
