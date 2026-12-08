"""Analyser for Registers 27 and 28 (SPEC_v8_SUBSTRATE_FLOW.md section 7).

Usage: python3 analyze_v8.py REG PATH.jsonl   (rows joined in seed order, one file per register)
"""
import sys

from analysis_nulls import load, report_diff, report_summary

REG_ARMS = {"27": ("CANON", "NOTRANSFER"), "28": ("CANON", "UNIFORM")}
CLASSES = ("amphidemon", "chronodemon", "xenodemon", "dwell", "no_option")


def main():
    reg, path = sys.argv[1], sys.argv[2]
    a, b = REG_ARMS[reg]
    by = load(path)
    seeds = sorted(by)
    print(f"Register {reg}: seeds {seeds[0]}-{seeds[-1]} (n={len(seeds)}), arms {a} vs {b}")
    report_diff(f"P1 novel viable per event, {a} - {b}", by, seeds, a, b, "novel_viable_per_event")
    report_diff(f"P2 viable per event, {a} - {b}", by, seeds, a, b, "viable_per_event")
    print("Descriptive (not tested):")
    report_summary(by, seeds, (a, b), ["events", "viable_per_event", "novel_viable_per_event",
                                       "distinct_outputs", "distinct_demon_sequences",
                                       "anti_lock_steps", "perm_drift", "max_wd"])
    for cell in (a, b):
        totals = {c: 0 for c in CLASSES}
        for s in seeds:
            for c in CLASSES:
                totals[c] += by[s][cell]["class_counts"][c]
        steps = sum(totals.values())
        shares = "; ".join(f"{c} {totals[c] / steps:.4f}" for c in CLASSES)
        print(f"  {cell} step shares: {shares}")


if __name__ == "__main__":
    main()
