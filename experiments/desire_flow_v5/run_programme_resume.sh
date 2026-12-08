#!/usr/bin/env bash
# Resumes Programme 8-13 after an interruption. Reruns R13 from seed 12860 (the chunk that was
# incomplete), then joins every register in seed order and runs the sealed analyser. Chunks that
# were already complete are not rerun. Same arithmetic as run_programme_chain.sh.
set -u
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
cd "$(dirname "$0")"
rm -f chunk_R13_12860-12909.jsonl
for ((s=12860; s<13110; s+=50)); do python3 run13_chunk.py R13 "$s" "$((s+50))" || echo "FAILED R13 $s"; done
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
