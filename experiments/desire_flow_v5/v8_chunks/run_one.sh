#!/bin/bash
# usage: run_one.sh REG START END  -> writes v8_chunks/register<REG>_<START>-<END-1>.jsonl (complete or partial)
set -e
cd "$(dirname "$0")/.."
REG=$1; S=$2; E=$3
OUT="v8_chunks/register${REG}_${S}-$((E-1)).jsonl"
rm -f "$OUT"
python3 run_v8.py "$REG" "$S" "$E" "$OUT"
echo "done $OUT $(wc -l < "$OUT")"
