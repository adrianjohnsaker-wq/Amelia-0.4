#!/bin/bash
# usage: run_one.sh REG START END -> v11_chunks/register<REG>_<START>-<END-1>.jsonl
set -e
cd "$(dirname "$0")/.."
REG=$1; S=$2; E=$3
OUT="v11_chunks/register${REG}_${S}-$((E-1)).jsonl"
rm -f "$OUT"
python3 -u run_v11.py "$REG" "$S" "$E" "$OUT"
echo "done $OUT $(wc -l < "$OUT")"
