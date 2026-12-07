#!/usr/bin/env bash
# Runs Programme 8-13 in 50-seed chunks (run13_chunk.py calls the sealed run13.job), joins
# the chunks in seed order to the full register files, and runs the sealed analyser.
# Single-threaded torch per worker (identical output; checked on a seed before the run).
set -u
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
cd "$(dirname "$0")"
chunks() { # reg start end step
  for ((s=$2; s<$3; s+=$4)); do python3 run13_chunk.py "$1" "$s" "$((s+$4))" || echo "FAILED $1 $s"; done
}
chunks R8  11410 11610 50
chunks R9  11610 11910 50
chunks R10 11910 12210 50
chunks R11 12210 12510 50
chunks R12 12510 12810 50
chunks R13 12810 13110 50
join() { # reg start end
  out="register${1#R}_$2-$(($3-1)).jsonl"
  : > "$out"
  for ((s=$2; s<$3; s+=50)); do cat "chunk_${1}_${s}-$((s+49)).jsonl" >> "$out"; done
  echo "joined $out $(wc -l < "$out") rows"
}
join R8 11410 11610; join R9 11610 11910; join R10 11910 12210
join R11 12210 12510; join R12 12510 12810; join R13 12810 13110
python3 analyze_register8_13.py > analysis_register8_13.txt
echo "ANALYSIS_DONE $(date +%T)"
