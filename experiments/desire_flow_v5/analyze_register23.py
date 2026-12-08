"""Sealed analyser for Register 23. Usage: python3 analyze_register23.py > analysis_register23.txt"""
import os
from analysis_nulls import HERE, load, report_diff, report_summary

SEEDS = list(range(15810, 16110))
by = load(os.path.join(HERE, "register23_15810-16109.jsonl"))
seeds = sorted(by)
assert seeds == SEEDS, "seed set differs from the registration"
print(f"Register 23: novel connections per event. Seeds 15810-16109, n = {len(seeds)}")
report_diff("P1 novel connections per event, CANON - WALK", by, seeds, "CANON", "WALK", "conn_per_event")
report_diff("P2 novel connections per event, CANON - UNI", by, seeds, "CANON", "UNI", "conn_per_event")
print("")
print("arm summaries (mean over seeds), with the tuple measure as descriptive:")
report_summary(by, seeds, ["CANON", "WALK", "UNI"], ["events", "conn_per_event", "novel_viable_per_event", "viable_per_event", "mean_flow_length"])
