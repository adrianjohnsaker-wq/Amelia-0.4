#!/bin/sh
# GEO-1 confirmatory cohort.  Run only after the seal commit.  1,000 seeds in each topology, thirteen arms each.
set -e
cd "$(dirname "$0")"
mkdir -p results
for t in hybrid canonical; do
  CG_TOPOLOGY=$t python3 regress_geo.py
  CG_TOPOLOGY=$t python3 run_geo.py --first-seed 220000001 --seeds 1000 --workers 4 --output results/geo_$t.json.xz
  CG_TOPOLOGY=$t python3 regress_geo.py
  CG_TOPOLOGY=$t python3 replay_geo.py results/geo_$t.json.xz
  python3 analyse_geo.py results/geo_$t.json.xz --label geo-1-v1-$t --out results/geo_${t}_analysis.json
done
