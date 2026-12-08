"""Sealed analyser for Register 22. Usage: python3 analyze_register22.py > analysis_register22.txt"""
import os
from analysis_nulls import HERE, load, report_diff, report_summary

SEEDS = list(range(15510, 15810))
by = load(os.path.join(HERE, "register22_15510-15809.jsonl"))
seeds = sorted(by)
assert seeds == SEEDS, "seed set differs from the registration"
print(f"Register 22: uniform null for the length-matched result. Seeds 15510-15809, n = {len(seeds)}")
report_diff("P1 novel viable per event, CANON - UNI", by, seeds, "CANON", "UNI", "novel_viable_per_event")
report_diff("P2 viable per event, CANON - UNI", by, seeds, "CANON", "UNI", "viable_per_event")
print("")
print("arm summaries (mean over seeds):")
report_summary(by, seeds, ["CANON", "UNI"], ["events", "viable_per_event", "novel_viable_per_event", "distinct_outputs", "mean_flow_length"])
