"""Run all six cells over a seed range. Usage: python3 run.py START END OUT.jsonl"""
import json, sys
import flow

start, end, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
n = 0
with open(out, "w") as f:
    for seed in range(start, end):
        for desire_on in (False, True):
            for mode in ("engine", "uniform", "shuffled"):
                r = flow.run(seed, desire_on, mode)
                f.write(json.dumps(r, sort_keys=True) + "\n")
                n += 1
print("wrote", n, "rows to", out)
