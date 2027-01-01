#!/bin/bash
cd "$(dirname "$0")"
for m in hybrid canonical; do
  CG_TOPOLOGY=$m GEO_FRAC=0.5 python3 pilot.py 40 > pilot_${m}_f0.5.txt 2>&1
  CG_TOPOLOGY=$m python3 pilot_ac.py 40 > pilot_ac_${m}.txt 2>&1
done
echo done > all_done.flag
