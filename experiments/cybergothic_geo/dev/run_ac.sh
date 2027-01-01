#!/bin/bash
cd "$(dirname "$0")"
for m in hybrid canonical; do CG_TOPOLOGY=$m python3 pilot_ac.py 40 > pilot_ac_${m}.txt 2>&1; done
echo done > ac_done.flag
