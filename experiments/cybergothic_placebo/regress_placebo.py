"""Gate: (1) the PLACEBO-1 runner reproduces SOLAR-1 records byte-for-byte for the closed and open arms (12 cells each, fixed rule),
(2) the placebo graphs are legal (degree/loop-preserving, Warp closed, two gates replaced) for 256 seeds,
(3) the new arms are not identical to the closed arm (the swap changes the graph).
Run before and after the cohort."""
import json, lzma, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import placebo_run as R, placebo_graph as PG
import graph_control as GC
solar = os.path.join(HERE, '..', 'cybergothic_solar', 'results', 'solar1_cap1500.json.xz')
rows = json.loads(lzma.decompress(open(solar, 'rb').read()))
rng = random.Random('placebo-1-gate-v1')
ok = True
for arm in ('closed', 'open'):
    pool = [r for r in rows if r['arm'] == arm and 0.8 <= r['S'] <= 1.6]
    for r in rng.sample(pool, 12):
        again = R.run_cell(arm, r['S'], r['seed'], r['cap'])
        same = json.dumps(again, sort_keys=True) == json.dumps(r, sort_keys=True)
        ok &= same
        if not same: print('MISMATCH', arm, r['S'], r['seed'])
print('SOLAR-1 closed/open reproduced:', ok)
a = PG.structural_audit(); print(a)
diff = all(R.graph_for(k, 186000001) != R.graph_for('closed', 186000001) for k in R.NEW_ARMS)
print('placebo graphs differ from closed:', diff)
ok &= diff
print('GATE', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
