"""Analyser for Registers 31 and 32 (SPEC_v11 section 2). Usage: python3 -u analyze_v11.py REG PATH.jsonl"""
import json
import statistics as st
import sys

from analysis_nulls import load, report_diff

REG_ARMS = {"31": ("CANON", "REWIRE"), "32": ("CANON", "NOTRANSFER")}


def main():
    reg, path = sys.argv[1], sys.argv[2]
    a, b = REG_ARMS[reg]
    by = load(path)
    seeds = sorted(by)
    print(f"Register {reg}: seeds {seeds[0]}-{seeds[-1]} (n={len(seeds)}), {a} vs {b}")
    report_diff(f"P1 novel viable per event, {a} - {b}", by, seeds, a, b, "novel_viable_per_event")
    report_diff(f"P2 viable per event, {a} - {b}", by, seeds, a, b, "viable_per_event")
    rows = [json.loads(l) for l in open(path)]
    for cell in (a, b):
        r = [x for x in rows if x["cell"] == cell]
        nv = [x for x in r if x["novel_viable_events"] > 0]
        print(f"{cell}: n={len(r)} novel viable/ev {st.fmean(x['novel_viable_per_event'] for x in r):.6f}; "
              f"novel viable/run {st.fmean(x['novel_viable'] for x in r):.2f}; "
              f"seeds with >=1 novel viable {len(nv)}; warp_closed {sum(x['warp_closed'] for x in r)}/{len(r)}")
        for part in ("nv_steps", "all_steps"):
            vals = [x[part] for x in r if x[part]]
            if not vals:
                continue
            reg_w = st.fmean(v["region"]["Warp"] for v in vals)
            reg_p = st.fmean(v["region"]["Plex"] for v in vals)
            reg_t = st.fmean(v["region"]["Time-Circuit"] for v in vals)
            cls = {k: st.fmean(v["class"][k] for v in vals) for k in ("chronodemon", "amphidemon", "xenodemon", "dwell", "jump")}
            syz = [v["syzygy_share_of_cross"] for v in vals if v["syzygy_share_of_cross"] is not None]
            print(f"  {part}: region Plex {reg_p:.3f} Warp {reg_w:.3f} Time-Circuit {reg_t:.3f}; "
                  f"classes " + ", ".join(f"{k} {v:.3f}" for k, v in cls.items()) +
                  f"; syzygy share of cross {st.fmean(syz):.3f}" if syz else "")


if __name__ == "__main__":
    main()
