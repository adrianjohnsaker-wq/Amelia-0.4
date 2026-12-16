"""Post-hoc correction of the registered cap-hit diagnostic (see RESULTS.md, deviation 1).

The sealed `confirm.py` counted `population_cap` events, but the archived fission code returns before add_agent when the
population is full, so that event is never emitted and the registered diagnostic never fires.  This script computes the
intended quantity from the saved sampled population series: a world 'near the cap' had at least 95% of the cap living at
some sampling tick.  A cell is censored when at least 25% of its worlds were near the cap (the registered threshold).
"""
import json, lzma, sys
rows = json.loads(lzma.decompress(open(sys.argv[1], 'rb').read()))
cap = rows[0]['cap']
out = {}
for arm in ('canonical', 'closed', 'open'):
    out[arm] = {}
    for S in sorted({r['S'] for r in rows}):
        rs = [r for r in rows if r['arm'] == arm and r['S'] == S]
        near = sum(max(r['pops']) >= 0.95 * cap for r in rs)
        out[arm][str(S)] = dict(near_cap=near, n=len(rs), fraction=near / len(rs), censored=near / len(rs) >= 0.25)
json.dump(dict(cap=cap, cells=out), open(sys.argv[2], 'w'), indent=1, sort_keys=True)
for arm in out:
    print(arm, [(S, v['near_cap']) for S, v in out[arm].items() if v['near_cap']], 'censored:', [S for S, v in out[arm].items() if v['censored']])
