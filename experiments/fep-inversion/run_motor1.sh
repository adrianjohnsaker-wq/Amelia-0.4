#!/usr/bin/env bash
# MOTOR-1 runs: regimes {B, DT, DTID, MOTOR, MOTORW} with the residual subject on; MOTOR and MOTORW with it off as the
# non-steering twins. 6000 steps each. Usage: run_motor1.sh <out dir> <first seed> <last seed> [jobs]
set -euo pipefail
O=$(realpath -m "$1"); A=$2; Z=$3; J=${4:-4}; mkdir -p "$O"; cd "$(dirname "$0")"
{ for s in $(seq "$A" "$Z"); do
    for r in B DT DTID MOTOR MOTORW; do echo "$r $s on"; done
    for r in MOTOR MOTORW; do echo "$r $s off"; done
  done; } |
  xargs -P "$J" -n 3 sh -c 'node --experimental-strip-types --no-warnings motor1.mjs "$0" "$1" 6000 "'"$O"'/$0_$1_$2.json" "$2" > /dev/null'
echo "runs: $(ls "$O"/*.json | wc -l)"
