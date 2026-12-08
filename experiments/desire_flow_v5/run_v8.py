"""Runner for Registers 27 and 28 (SPEC_v8_SUBSTRATE_FLOW.md).

Usage: python3 run_v8.py REG START END OUT.jsonl
  REG 27: arms CANON, NOTRANSFER.   REG 28: arms CANON, UNIFORM.
Seeds START <= seed < END. One row per (seed, arm), appended to OUT.jsonl.
"""
import json
import sys

from flow_v8 import run

ARMS = {"27": ("CANON", "NOTRANSFER"), "28": ("CANON", "UNIFORM")}


def main():
    reg, start, end, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    with open(out, "a") as f:
        for seed in range(start, end):
            for arm in ARMS[reg]:
                r = run(seed, arm)
                r["register"] = int(reg)
                r["cell"] = arm
                f.write(json.dumps(r, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
