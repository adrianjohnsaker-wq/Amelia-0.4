"""CYBERANIMA-1 run 9, DEVELOPMENT CHECK (not a result). The run-9 summary has zero population-cap refusals, and the
fission path refuses silently at the cap (legacy_engine.py, fission: returns before add_agent). So zero refusals cannot show
the cap never bound. This reruns eight run-9 live replicates (seeds 67001 + 2r) at dose 1 and dose 4 with run 9's own
run9() and reports the living count per interval, the cap from the engine's configuration, and the events counted.
  PYTHONDONTWRITEBYTECODE=1 python3 probe_cap_check.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import runb9_engine as R9  # noqa: E402

rows = []
cap = None
for r in range(8):
    sP, sQ = 67001 + 2 * r, 67002 + 2 * r
    for d in (1.0, 4.0):
        o = R9.run9(sP, sQ, 'live', dose=d, K=2000)
        row = {'replicate': r, 'dose': d}
        for name in ('P', 'Q'):
            al = o[name]['alive']
            row[name] = {'max_alive_at_interval_end': int(al.max()), 'mean_alive': float(al.mean()),
                         'intervals_at_or_above_180': int((al >= 180).sum()),
                         'population_cap_events': float(o[name]['caps'].sum()),
                         'births': float(o[name]['births'].sum()), 'deaths': float(o[name]['deaths'].sum())}
        rows.append(row)
        print(json.dumps(row), flush=True)
out = {'what': 'run-9 development check: living count against the cap, eight live replicates at doses 1 and 4 (not a result)',
       'rows': rows}
with open(os.path.join(HERE, 'probe_cap_check.json'), 'w') as f:
    json.dump(out, f, indent=1)
print('written probe_cap_check.json')
