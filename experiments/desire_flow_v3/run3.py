"""Run the six conditions over a seed range. Usage: python3 run2.py START END OUT.jsonl"""
import json, sys
import flow3
start, end, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
n = 0
with open(out, "w") as f:
    for seed in range(start, end):
        for desire_on in (False, True):
            for proc in ("none", "numogram", "shuffled", "random"):
                f.write(json.dumps(flow3.run(seed, desire_on, proc), sort_keys=True) + "\n")
                n += 1
print("wrote", n, "rows to", out)
