"""Sealed analyser for Register 26 (REGISTER_26_STREAM_CHANNELS.md). Usage: python3 analyze_register26.py > analysis_register26.txt
Input: register26_16710-17009.jsonl. Four primaries at 98.75% (alpha = 0.0125): indices 62 and 9 937."""
import os
from analysis_nulls import HERE, boot, load, mean, verdict

SEEDS = list(range(16710, 17010))
by = load(os.path.join(HERE, "register26_16710-17009.jsonl"))
seeds = sorted(by)
assert seeds == SEEDS, "seed set differs from the registration"
print(f"Register 26: stream channels. Seeds 16710-17009, n = {len(seeds)}")
primaries = [
    ("P1 stream effect without the Numogram, NONE_STREAM - NONE_OFF", "NONE_STREAM", "NONE_OFF"),
    ("P2 stream effect with routing, ROUTE_STREAM - ROUTE_OFF", "ROUTE_STREAM", "ROUTE_OFF"),
    ("P3 walk-channel contribution, ROUTE_STREAM - WALK_OFF", "ROUTE_STREAM", "WALK_OFF"),
    ("P4 tie-break-channel contribution, ROUTE_STREAM - TIE_OFF", "ROUTE_STREAM", "TIE_OFF"),
]
for label, a, b in primaries:
    d = [by[s][a]["novel_viable_per_event"] - by[s][b]["novel_viable_per_event"] for s in seeds]
    m, lo, hi = boot(d, alpha=0.0125)
    print(f"primary {label}: mean {m:+.6f}, 98.75% CI [{lo:+.6f}, {hi:+.6f}]  {verdict(lo, hi)}")
print("")
print("arm summaries (mean over seeds):")
cells = ["NONE_OFF", "NONE_STREAM", "ROUTE_OFF", "ROUTE_STREAM", "WALK_OFF", "TIE_OFF"]
for cell in cells:
    rows = [by[s][cell] for s in seeds]
    print(f"  {cell}: events {mean([r['events'] for r in rows]):.1f}; "
          f"viable/event {mean([r['viable_per_event'] for r in rows]):.5f}; "
          f"novel viable/event {mean([r['novel_viable_per_event'] for r in rows]):.5f}; "
          f"distinct/run {mean([r['distinct_outputs'] for r in rows]):.1f}; "
          f"mean length {mean([r['mean_flow_length'] for r in rows]):.4f}")
print("")
same_ev = sum(1 for s in seeds if len({by[s][c]["events"] for c in cells}) == 1)
print(f"checks: seeds with identical event counts across all six arms: {same_ev} of {len(seeds)}")
rhos = [by[s]["ROUTE_STREAM"]["rho"] for s in seeds if by[s]["ROUTE_STREAM"]["rho"] is not None and by[s]["ROUTE_STREAM"]["rho"] == by[s]["ROUTE_STREAM"]["rho"]]
if rhos:
    m, lo, hi = boot(rhos, alpha=0.025)
    print(f"descriptive readback rho, ROUTE_STREAM (n = {len(rhos)}): mean {m:+.4f}, 97.5% CI [{lo:+.4f}, {hi:+.4f}]")
