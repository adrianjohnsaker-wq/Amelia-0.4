"""Sealed analyser for Register 24. Usage: python3 analyze_register24.py > analysis_register24.txt"""
import os
from analysis_nulls import HERE, load, report_diff, report_summary

SEEDS = list(range(16110, 16410))
by = load(os.path.join(HERE, "register24_16110-16409.jsonl"))
seeds = sorted(by)
assert seeds == SEEDS, "seed set differs from the registration"
print(f"Register 24: feedback variant (zeta = 0.05). Seeds 16110-16409, n = {len(seeds)}")
report_diff("P1 novel viable per event, CANON - WALK", by, seeds, "CANON", "WALK", "novel_viable_per_event")
report_diff("P2 novel viable per event, CANON - UNI", by, seeds, "CANON", "UNI", "novel_viable_per_event")
print("")
print("arm summaries (mean over seeds):")
report_summary(by, seeds, ["CANON", "WALK", "UNI"], ["events", "viable_per_event", "novel_viable_per_event", "distinct_outputs", "mean_flow_length"])
