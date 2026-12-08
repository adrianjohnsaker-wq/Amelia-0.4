"""Analyser for Registers 29 and 30 (SPEC_v10_JUMP.md section 3). Usage: python3 analyze_v10.py REG PATH.jsonl"""
import sys

from analysis_nulls import load, report_diff, report_summary

REG_ARMS = {"29": ("JUMP_WARP", "NOJUMP"), "30": ("JUMP_WARP", "JUMP_ANY")}


def main():
    reg, path = sys.argv[1], sys.argv[2]
    a, b = REG_ARMS[reg]
    by = load(path)
    seeds = sorted(by)
    print(f"Register {reg}: seeds {seeds[0]}-{seeds[-1]} (n={len(seeds)}), {a} vs {b}")
    report_diff(f"P1 novel viable per event, {a} - {b}", by, seeds, a, b, "novel_viable_per_event")
    report_diff(f"P2 viable per event, {a} - {b}", by, seeds, a, b, "viable_per_event")
    print("Descriptive (not tested):")
    report_summary(by, seeds, (a, b), ["events", "distinct_outputs", "distinct_demon_sequences", "warp_share",
                                       "zone_entropy", "jumps_per_event", "wd_top_row_share"])


if __name__ == "__main__":
    main()
