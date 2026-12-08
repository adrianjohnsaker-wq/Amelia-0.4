"""Sealed analyser for Register 25 (readback). Usage: python3 analyze_register25.py > analysis_register25.txt"""
import math
import os
from analysis_nulls import HERE, boot, load, mean, report_diff, report_summary, verdict

SEEDS = list(range(16410, 16710))
by = load(os.path.join(HERE, "register25_16410-16709.jsonl"))
seeds = sorted(by)
assert seeds == SEEDS, "seed set differs from the registration"
print(f"Register 25: readback variant (stream into the record). Seeds 16410-16709, n = {len(seeds)}")

rhos = [by[s]["STREAM"]["rho"] for s in seeds if by[s]["STREAM"]["rho"] is not None and math.isfinite(by[s]["STREAM"]["rho"])]
m, lo, hi = boot(rhos)
print(f"primary P1 readback rho (STREAM, seeds with finite rho n = {len(rhos)}): mean {m:+.4f}, 97.5% CI [{lo:+.4f}, {hi:+.4f}]  "
      f"{'SUPPORTED (lower bound above 0)' if lo > 0 else 'NOT SUPPORTED (lower bound not above 0)'}")
report_diff("P2 novel viable per event, STREAM - NOSTREAM", by, seeds, "STREAM", "NOSTREAM", "novel_viable_per_event")
print("")
differ = sum(1 for s in seeds if by[s]["STREAM"]["digest"] != by[s]["NOSTREAM"]["digest"])
print(f"descriptive: seeds whose output sequence differs between NOSTREAM and STREAM: {differ} of {len(seeds)}")
print("")
print("arm summaries (mean over seeds):")
report_summary(by, seeds, ["NOSTREAM", "STREAM"], ["events", "viable_per_event", "novel_viable_per_event", "distinct_outputs", "mean_flow_length"])
