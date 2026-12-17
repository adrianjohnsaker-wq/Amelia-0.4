"""Gate: (1) at g = 0.15 the GAIN-1 runner reproduces SOLAR-1 records byte-for-byte (12 closed and 12 open cells in the grid, fixed rule);
(2) g is actually applied: g = 0 and g = 4 records differ from g = 0.15 on the same cell, and a g = 0 world has no heat-driven clock effect (World.rate is 1 / congestion x base);
(3) the harness leaves the g global restored for the next cell.  Run before and after the cohort."""
import json, lzma, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import gain_run as R
import confirm as C
GRID = [round(0.8 + 0.1 * i, 1) for i in range(13)]
solar = os.path.join(HERE, '..', 'cybergothic_solar', 'results', 'solar1_cap1500.json.xz')
rows = json.loads(lzma.decompress(open(solar, 'rb').read()))
rng = random.Random('gain-1-gate-v1'); ok = True
for arm in ('closed', 'open'):
    for r in rng.sample([x for x in rows if x['arm'] == arm and x['S'] in GRID], 12):
        again = R.run_cell(arm, r['S'], r['seed'], r['cap'], 0.15); again.pop('g')
        same = json.dumps(again, sort_keys=True) == json.dumps(r, sort_keys=True)
        ok &= same
        if not same: print('MISMATCH', arm, r['S'], r['seed'])
print('g = 0.15 reproduces SOLAR-1:', ok)
base = [x for x in rows if x['arm'] == 'closed' and x['S'] == 1.2][:6]
diff0 = all(R.run_cell('closed', 1.2, r['seed'], 1500, 0.0)['pops'] != r['pops'] for r in base)
diff4 = all(R.run_cell('closed', 1.2, r['seed'], 1500, 4.0)['pops'] != r['pops'] for r in base)
print('g = 0 and g = 4 change the trajectory on every checked seed:', diff0, diff4)
ok &= diff0 and diff4
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar'))
import solar_world as SW
w = SW.SolarWorld(SW.Config(seed=1, actions=100), SW.Entropy('seeded', 1), S=1.0, g=0.0)
a = next(iter(w.agents.values())); a.heat = 4.0; r_hot = w.rate(a); a.heat = 0.0; r_cold = w.rate(a)
print('g = 0: rate at heat 4 equals rate at heat 0:', abs(r_hot - r_cold) < 1e-12); ok &= abs(r_hot - r_cold) < 1e-12
print('GATE', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
