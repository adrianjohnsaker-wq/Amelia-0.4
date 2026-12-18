"""WIRE-1 gate.  (1) Each generated graph is degree-matched, keeps self loops, has no Warp exit.  (2) syz_kept keeps all ten syzygy edges; syz_broken has
no more syzygy edges than closed.  (3) The canonical arm, given as an explicit adjacency, reproduces SOLAR-2's graph=None canonical world exactly
(run_cell records identical).  (4) Different arms produce different worlds."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar2'))
import confirm2 as C
import graph_control as GC
import wire_graph as W
orig_graph_for = C.graph_for
ok = True
for seed in range(1, 41):
    for arm in ('closed', 'syz_kept', 'syz_broken'):
        g = W.build(arm, seed)
        GC.validate(g, 0)
        if arm == 'syz_kept': ok &= W.n_syz(g) == 10
        if arm == 'syz_broken': ok &= W.n_syz(g) <= W.n_syz(W.closed(seed))
print('graphs valid, syzygy conditions', ok)
rows = {}
for seed in (194000001, 194000002, 194000003):
    C.graph_for = orig_graph_for
    base = C.run_cell('canonical', 1.2, seed, 1500)
    import run_wire as R; C.graph_for = R.graph_for     # the wire graph_for
    new = C.run_cell('canonical', 1.2, seed, 1500)
    same = json.dumps(base, sort_keys=True) == json.dumps(new, sort_keys=True)
    print('seed', seed, 'explicit canonical == SOLAR-2 canonical:', same); ok &= same
    syz = C.run_cell('syz_broken', 1.2, seed, 1500)
    print('   syz_broken differs from canonical:', syz['births_total'] != new['births_total'] or syz['meltdowns'] != new['meltdowns'])
    ok &= syz['births_total'] != new['births_total'] or syz['meltdowns'] != new['meltdowns']
print('GATE', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
