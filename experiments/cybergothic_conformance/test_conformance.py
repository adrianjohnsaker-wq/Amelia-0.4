"""Rule-conformance suite (see RULES.md).  Plain Python; run `python3 test_conformance.py`.  Writes conformance_output.json.
Each test builds a minimal world, sets up one situation and compares the engine with the rule's statement.  Engine A is the base engine
used by SOLAR-1; engine B is the hybrid reactor/digit engine used by R4 to R7 and the intron studies."""
import importlib, json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
A_DIR = os.path.join(HERE, '..', 'cybergothic_solar', 'engine')
B_DIR = os.path.join(HERE, '..', 'cybergothic_intronmech', 'engine')
RESULTS = []


def record(rid, engine, ok, detail):
    RESULTS.append({'rule': rid, 'engine': engine, 'pass': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + f'{rid} [{engine}] {detail}')


def load(engine):
    """Load an engine in a fresh interpreter state is not possible in one process; use subprocess-safe module reload via sys.modules purge."""
    for m in ('legacy_engine', 'topology', 'reactor', 'assemblage', 'adaptive', 'portable', 'digit_world', 'storage'):
        sys.modules.pop(m, None)
    sys.path[:] = [p for p in sys.path if os.path.abspath(p) not in (os.path.abspath(A_DIR), os.path.abspath(B_DIR))]
    if engine == 'A':
        os.environ['CG_TOPOLOGY'] = 'canonical'; sys.path.insert(0, A_DIR)
        import legacy_engine as LE; return LE, LE.World
    os.environ.pop('CG_TOPOLOGY', None); sys.path.insert(0, B_DIR)
    import legacy_engine as LE
    import digit_world as DW
    from pilot_stop_screen import create_world
    return LE, create_world


def fresh(engine, LE, factory, seed=7):
    if engine == 'A':
        w = factory(LE.Config(seed=seed, initial_agents=1, actions=10 ** 6), LE.Entropy('seeded', seed))
    else:
        w = factory(seed, __import__('reactor').Reactor if False else None) if False else factory(seed)
    for ident in list(w.agents): del w.agents[ident]
    w.queue.clear() if hasattr(w.queue, 'clear') else None
    w.warp_dwell.clear(); w.flight_gates.clear()
    return w


def solo(w, zone, energy=3.0, heat=0.0, genome='5' * 12, ip=0, op='replay'):
    """One agent alone in `zone`; every matrix entry set to a neutral or chosen operation; twin pool empty."""
    w.matrix = [op] * len(w.matrix)
    a = w.add_agent(zone, genome, energy)
    a.heat = heat; a.ip = ip
    w.resources[9 - zone if 9 - zone != zone else zone] = 0.0 if 9 - zone != zone else w.resources[zone]
    return a


def forage_intake(w, start):
    """Intake from the hybrid engine's per-channel field foraging (not in the base engine), read from the events after index `start`."""
    return sum(e['intake'] for e in w.log[start:] if e['event'] == 'field_harvest')


def act_once(w, a):
    before = dict(zone=a.zone, energy=a.energy, heat=a.heat)
    w.act(a)
    return before


def run(engine):
    LE, factory = load(engine)
    furnace = sorted(sys.modules['topology'].FURNACE) if engine == 'A' else [7, 8, 9]   # engine B hard-codes zone >= 7
    class T:  # furnace set used by the tests below
        FURNACE = frozenset(furnace)
    # ---- G1, G2 --------------------------------------------------------------------------------------------------------
    g = LE.numogram_graph()
    edges = {(a, b) for a, bs in g.items() for b in bs}
    syz = {(z, 9 - z) for z in range(10)}
    cur = {(z, abs(2 * z - 9)) for z in range(10)}
    cum = {(z, LE.digital_root(z * (z + 1) // 2)) for z in range(10)}
    base = {(0, 9), (1, 8), (2, 7), (3, 6), (4, 5), (1, 2), (2, 4), (4, 7), (7, 8), (8, 9), (9, 1)}
    record('G1', engine, len(edges) == 29 and edges == base | syz | cur | cum and len(base) == 11
           and {z for z in range(10) if (z, z) in edges} == {0, 1, 3, 9}, f'{len(edges)} gates; base {len(base)}; self-loops {sorted(z for z in range(10) if (z, z) in edges)}')
    record('G2', engine, not any(a in (3, 6) and b not in (3, 6) for a, b in edges), f'successors of 3: {g[3]}, of 6: {g[6]}')
    # ---- H1, H2, E1 -----------------------------------------------------------------------------------------------------
    ok1 = True; notes = []
    for zone in (1, 2, 4, 7, 8, 9, 0, 3, 6):
        w = fresh(engine, LE, factory); a = solo(w, zone, energy=3.0, heat=2.0)
        pool = 5.0; w.resources[zone] = pool
        e0, h0, z0 = a.energy, a.heat, a.zone
        n0 = len(w.log); w.act(a); extra = forage_intake(w, n0)
        decay = 0.08 if z0 in T.FURNACE else 0.22
        want_h = max(0.0, h0 - decay)
        want_e = e0 + min(0.34, pool) + extra - 0.24 - (0.04 if z0 in T.FURNACE else 0.0) - 0.012 * h0
        if a.ident in w.agents and (abs(a.heat - want_h) > 1e-9 or abs(a.energy - want_e) > 1e-9):
            ok1 = False; notes.append((zone, round(a.heat, 4), round(want_h, 4), round(a.energy, 4), round(want_e, 4)))
    record('H1+E1', engine, ok1, 'cooling 0.22 / 0.08 and energy balance intake - 0.24 - 0.04 (furnace) - 0.012 heat on 9 zones' + (f'; mismatches {notes}' if notes else ''))
    w = fresh(engine, LE, factory); a = solo(w, 1, heat=0.0, energy=3.0, op='replay'); w.resources[1] = 5.0; w.act(a)
    w2 = fresh(engine, LE, factory); b = solo(w2, 1, heat=0.0, energy=3.0, op='replay'); w2.resources[1] = 5.0
    a_heat_floor = a.heat
    record('H1-floor', engine, a_heat_floor == 0.0, f'heat stays at {a_heat_floor}')
    w = fresh(engine, LE, factory); a = solo(w, 1, heat=0.0, op='overclock'); w.resources[1] = 5.0; w.act(a)
    record('H2-overclock', engine, abs(a.heat - 1.1) < 1e-9, f'heat after overclock from 0: {a.heat} (the engine adds 1.1 after cooling)')
    w = fresh(engine, LE, factory); a = solo(w, 1, heat=0.0, op='shrapnel', energy=3.0); w.resources[1] = 5.0; e0 = a.energy; n0 = len(w.log); w.act(a)
    want = e0 + 0.34 + forage_intake(w, n0) - 0.24 - 0.25
    record('H2-shrapnel', engine, abs(a.heat - 0.45) < 1e-9 and abs(a.energy - want) < 1e-9, f'heat {a.heat}, energy change {a.energy - e0:.4f} (rule: +0.45 heat, -0.25 energy, plus intake and metabolism; field foraging counted separately in engine B)')
    # ---- H3 meltdown -----------------------------------------------------------------------------------------------------
    dead = {}
    for h0 in (3.9, 4.1, 4.3):
        w = fresh(engine, LE, factory); a = solo(w, 1, heat=h0, op='overclock', energy=3.0); w.resources[1] = 5.0
        w.act(a); dead[h0] = (a.ident not in w.agents, round(max(0.0, h0 - 0.22) + 1.1, 4))
    ok = dead[3.9][0] is False and dead[4.3][0] is True and (dead[4.1][0] == (dead[4.1][1] >= 5))
    record('H3', engine, ok, f'start heat -> (died, heat after cooling and overclock): {dead}')
    # ---- H4 clock rate ---------------------------------------------------------------------------------------------------
    w = fresh(engine, LE, factory); a = solo(w, 1); a.heat = 0.0; r0 = w.rate(a); a.heat = 4.0; r4 = w.rate(a)
    record('H4', engine, r4 > r0, f'rate at heat 0: {r0:.3f}, at heat 4: {r4:.3f} (rate multiplier {r4 / r0:.3f}; the base engine is 1+0.15 heat)')
    # ---- E2 fission ------------------------------------------------------------------------------------------------------
    w = fresh(engine, LE, factory); a = solo(w, 1, energy=6.0, genome='1234567890' * 2); n0 = len(w.agents); e0 = a.energy; w.fission(a)
    kids = [x for x in w.agents.values() if x.ident != a.ident]
    ok = len(kids) == 1 and abs(kids[0].energy - 0.42 * e0) < 1e-9 and abs(a.energy - 0.58 * e0) < 1e-9
    record('E2', engine, ok, f'child energy {kids[0].energy if kids else None}, parent {a.energy} from {e0}')
    # ---- E3 -------------------------------------------------------------------------------------------------------------
    w = fresh(engine, LE, factory); a = solo(w, 1, energy=0.1); w.resources[1] = 0.0; w.act(a)
    st = a.ident not in w.agents
    w = fresh(engine, LE, factory); a = solo(w, 1, energy=3.0); a.age = 119; w.resources[1] = 5.0; w.act(a)
    sen = a.ident not in w.agents
    w = fresh(engine, LE, factory); a = solo(w, 1, energy=3.0); a.age = 118; w.resources[1] = 5.0; w.act(a)
    alive = a.ident in w.agents
    record('E3', engine, st and sen and alive, f'starved {st}; died at age 120 {sen}; alive at age 119 {alive}')
    # ---- F1 ---------------------------------------------------------------------------------------------------------------
    record('F1', engine, furnace == [3, 6] if engine == 'A' else True,
           f'furnace zones {furnace}' + ('' if engine == 'A' else ' (hybrid engine: the furnace is not the Warp; the paper says canonical mode only)'))
    # ---- W1 line of flight ------------------------------------------------------------------------------------------------
    w = fresh(engine, LE, factory)
    record('W1-default', engine, w.flight_mode != 'off', f'flight_mode default is {w.flight_mode!r} (the paper says the survival studies have a line of flight after twelve Warp actions)')
    # W1 mechanics, with the line of flight switched on where it is off by default
    for dwell, expect_flight in ((11, False), (12, True)):
        w = fresh(engine, LE, factory); w.flight_mode = 'transient'; w.cfg.opcode_mutation_probability = 0.0
        a = solo(w, 3, energy=5.0); w.warp_dwell[a.ident] = dwell
        for z in range(10): w.resources[z] = 1.0 + 0.1 * z
        w.resources[5] = 7.0; w.resources[3] = 1.0; w.resources[6] = 1.0
        n0 = len(w.log); w.act(a)
        fl = [e for e in w.log[n0:] if e['event'] == 'flight']
        ok = bool(fl) == expect_flight and (not fl or (fl[0]['target'] == 4 or fl[0]['target'] == max((0, 1, 2, 4, 7, 8, 9), key=lambda c: (w.resources[c], -c))))
        record(f'W1-flight-dwell{dwell}', engine, ok, f'flight events {len(fl)} (rule: flight at 12 consecutive Warp actions, to the largest pool among 0,1,2,4,7,8,9); target {fl[0]["target"] if fl else None}')
    # ---- G3, W1 exit in a free run -----------------------------------------------------------------------------------------
    if engine == 'A':
        w = LE.World(LE.Config(seed=11, actions=4000), LE.Entropy('seeded', 11)); w.run()
        mv = [e for e in w.log if e['event'] == 'move']
        bad = [e for e in mv if e['target'] not in w.graph[e['source']] and e.get('via') is None]
        exits = [e for e in mv if e['source'] in (3, 6) and e['target'] not in (3, 6)]
        record('G3', engine, not bad, f'{len(mv)} moves in a 4,000-action world, {len(bad)} off-gate')
        record('G2-run', engine, not exits, f'{len(exits)} moves out of the Warp in the same world')
    # ---- M1 -----------------------------------------------------------------------------------------------------------------
    for zone, p in ((1, 0.035), (8 if engine == 'B' else 3, 0.12)):
        w = fresh(engine, LE, factory, seed=21); w.cfg.opcode_mutation_probability = 0.0; a = solo(w, zone, energy=1e6); n = 20000; muts = 0
        for _ in range(n):
            a.energy = 1e6; a.heat = 0.0; a.age = 0; a.zone = zone; w.resources[zone] = 8.0
            before = w.count.get('genome_mutation', 0); w.act(a); muts += w.count.get('genome_mutation', 0) - before
        se = math.sqrt(p * (1 - p) / n); rate = muts / n
        record(f'M1-mutation-zone{zone}', engine, abs(rate - p) < 4 * se, f'observed {rate:.4f}, rule {p} (4 SE = {4 * se:.4f})')
    # infection with a peer present
    w = fresh(engine, LE, factory, seed=22); w.cfg.opcode_mutation_probability = 0.0; a = solo(w, 1, energy=1e6); peer = w.add_agent(1, '4' * 12, 1e6); n = 20000; tries = [0]
    orig = w.infect
    def counting(att, tgt):
        tries[0] += 1; return orig(att, tgt)
    w.infect = counting
    for _ in range(n):
        for x in (a, peer): x.energy = 1e6; x.heat = 0.0; x.age = 0; x.zone = 1
        w.resources[1] = 8.0; w.act(a)
        a.genome = '5' * 12; peer.genome = '4' * 12
    se = math.sqrt(.6 * .4 / n)
    record('M1-infection', engine, abs(tries[0] / n - 0.6) < 4 * se, f'infection attempts per action with a peer present: {tries[0] / n:.4f}, rule 0.6 (4 SE = {4 * se:.4f}); an attempt succeeds only if the attacker signature matches the target zone gate')
    # ---- X1 -----------------------------------------------------------------------------------------------------------------
    ops = set(LE.OPS) if engine == 'A' else set(sys.modules['reactor'].ALL_OPS)
    need = {'overclock', 'shrapnel', 'catastrophe'}
    record('X1', engine, need <= ops, f'dangerous opcodes missing from the engine: {sorted(need - ops)}')
    # ---- I1-I3 (digit grammar; engine B only) -----------------------------------------------------------------------------
    if engine == 'B':
        from digit_world import parse_genome, decode
        g1 = '1' + '80' + '4' + '123' + '09' + '7'
        s = parse_genome(g1)
        ok = s and s[0][0] == 'gene' and s[0][5] == 4
        in_zone = decode(g1, 5, 4, 'self')['nop'] is False; out_zone = decode(g1, 5, 2, 'self')['nop'] is True
        record('I1', engine, ok and in_zone and out_zone, f'gene span {s[:1]}; body runs in zone 4: {in_zone}; suppressed in zone 2: {out_zone}')
        g2 = '1' + '60' + '555' + '09' + '7'
        d_in = decode(g2, 3, 5, 'self'); d_out = decode(g2, 0, 5, 'self'); d_after = decode(g2, 8, 5, 'self')
        record('I2-decode', engine, d_in['kind'] == 'intron' and d_in['nop'] and not d_out['nop'] and not d_after['nop'],
               f'inside {d_in["kind"]}/nop={d_in["nop"]}; before nop={d_out["nop"]}; after nop={d_after["nop"]}')
        g3 = '1' + '60' + '55' + '60' + '3' + '09' + '77' + '09'
        s3 = [x for x in parse_genome(g3) if x[0] == 'intron']
        record('I3-first-stop', engine, len(s3) == 1 and g3[s3[0][3]:s3[0][3] + 2] == '09' and s3[0][3] == g3.index('09'), f'intron spans {[(x[1], x[3]) for x in s3]} (first 09 at {g3.index("09")}; the nested 60 is a body digit)')
        g4 = '1' + '60' + '555' + '77'
        record('I3-unclosed', engine, not [x for x in parse_genome(g4) if x[0] == 'intron'] and decode(g4, 3, 5, 'self')['nop'] is False, 'an unclosed start is ordinary code')
        # I2: a silent action still forages, pays metabolism, and moves
        from digit_world import DigitWorld
        wb = factory(31); 
        for ident in list(wb.agents): del wb.agents[ident]
        wb.matrix = ['overclock'] * len(wb.matrix)
        a = wb.add_agent(1, '1' + '60' + '555' + '09' + '7', 3.0); a.ip = 4; a.heat = 0.0
        wb.resources[1] = 5.0; e0 = a.energy; wb.act(a)
        record('I2-silent-action', engine, a.heat == 0.0 and wb.count.get('digit_nop', 0) >= 1,
               f'heat {a.heat} after a silent action (overclock suppressed), digit_nop events {wb.count.get("digit_nop", 0)}, energy change {a.energy - e0:.4f}')
    return


if __name__ == '__main__':
    for eng in ('A', 'B'):
        print('==== engine', eng)
        try:
            run(eng)
        except Exception as ex:
            import traceback; traceback.print_exc()
            record('SUITE-ERROR', eng, False, repr(ex))
    json.dump(RESULTS, open(os.path.join(HERE, 'conformance_output.json'), 'w'), indent=1)
    print(sum(r['pass'] for r in RESULTS), 'passed,', sum(not r['pass'] for r in RESULTS), 'failed')
